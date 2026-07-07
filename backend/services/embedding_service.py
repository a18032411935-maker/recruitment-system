"""
语义向量 Embedding 服务
sentence-transformers + FAISS: 两阶段检索 (Embedding Recall → 5维 Rerank)

架构:
  用户画像 → embed(text) → FAISS Top-K 召回 → 5维加权 Rerank → 推荐结果

模型选择:
  - BAAI/bge-small-zh-v1.5: 512维, ~30MB, 速度快 (默认)
  - BAAI/bge-m3:          1024维, ~2GB, 多语言+长文本 (生产推荐)
"""
import json
import time
import os
import numpy as np
from models import db
from models.job import Job
from models.skill import Skill


class EmbeddingService:
    """向量化 + FAISS 检索服务"""

    _instance = None
    _model = None
    _index = None          # FAISS index
    _job_ids = []          # index 槽位 → job.id
    _embeddings = None     # (n, dim) 缓存的原始向量
    _dim = 512
    _built = False

    MODEL_NAME = os.environ.get(
        'EMBEDDING_MODEL', 'BAAI/bge-small-zh-v1.5'
    )

    # 镜像站 (中国大陆用户请设置: export HF_ENDPOINT=https://hf-mirror.com)
    _model_available = True
    _model_error = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    # ==================== 模型加载 ====================

    @classmethod
    def _ensure_model(cls):
        """懒加载 sentence-transformers 模型（带超时和优雅降级）"""
        if cls._model is not None:
            return
        if not cls._model_available:
            return

        try:
            from sentence_transformers import SentenceTransformer
            import socket

            # 先测 huggingface 连通性（避免长时间超时）
            s = socket.socket()
            s.settimeout(3)
            try:
                s.connect(('huggingface.co', 443))
                s.close()
            except Exception:
                s.close()
                raise ConnectionError(
                    'huggingface.co 不可达。请设置: '
                    'export HF_ENDPOINT=https://hf-mirror.com'
                )

            cls._model = SentenceTransformer(
                cls.MODEL_NAME,
                trust_remote_code=False,
            )
            cls._dim = cls._model.get_sentence_embedding_dimension()
            print(f"[EmbeddingService] 模型加载完成: {cls.MODEL_NAME} ({cls._dim}维)")
        except ImportError:
            cls._model_available = False
            cls._model_error = 'sentence-transformers 未安装。pip install sentence-transformers'
            print(f"[EmbeddingService] {cls._model_error}，使用 fallback")
        except Exception as e:
            cls._model_available = False
            cls._model_error = (
                f'模型不可用 ({str(e)[:80]})。 '
                '请: pip install sentence-transformers && export HF_ENDPOINT=https://hf-mirror.com'
            )
            print(f"[EmbeddingService] {cls._model_error}，使用 fallback (char n-gram)")
            cls._model = None
            cls._dim = 128

    # ==================== 索引构建 ====================

    @classmethod
    def build_index(cls, force=False):
        """
        为全库岗位构建 FAISS 索引。
        - 首次调用：从 DB 加载所有岗位 → 生成 embedding → 构建 FAISS 索引
        - 后续调用：直接复用缓存的索引（除非 force=True）
        """
        if cls._built and not force:
            return {
                'status': 'ok',
                'cached': True,
                'total': len(cls._job_ids),
                'dim': cls._dim,
            }

        cls._ensure_model()
        all_jobs = Job.query.all()
        if len(all_jobs) < 5:
            return {'status': 'error', 'message': '数据不足，请先生成岗位数据'}

        # 1. 构建每岗位的文本
        texts = []
        cls._job_ids = []
        for job in all_jobs:
            skills_str = ', '.join([s.name for s in job.skills.all()][:8])
            text = f"岗位: {job.title}。行业: {job.industry}。技能: {skills_str}。描述: {job.description[:300]}。要求: {job.requirements[:200]}"
            texts.append(text)
            cls._job_ids.append(job.id)

        # 2. 生成 embeddings
        t0 = time.time()
        if cls._model is not None:
            # 批量编码（比逐条快 10x+）
            cls._embeddings = cls._model.encode(
                texts,
                batch_size=64,
                show_progress_bar=False,
                normalize_embeddings=True,  # L2 归一化 → 内积 = 余弦相似度
            )
        else:
            # Fallback: 简陋的 TF-IDF 式向量（字符级 n-gram hash）
            cls._embeddings = cls._fallback_embed(texts)

        encode_time = int((time.time() - t0) * 1000)

        # 3. 构建 FAISS 索引
        t0 = time.time()
        try:
            import faiss
            cls._index = faiss.IndexFlatIP(cls._dim)  # Inner Product (已归一化 = Cosine)
            cls._embeddings = cls._embeddings.astype(np.float32)
            cls._index.add(cls._embeddings)
            index_time = int((time.time() - t0) * 1000)
        except ImportError:
            return {'status': 'error', 'message': 'faiss-cpu 未安装。请运行: pip install faiss-cpu'}

        cls._built = True
        print(f"[EmbeddingService] 索引构建完成: {len(cls._job_ids)} 岗位, "
              f"encode={encode_time}ms, index={index_time}ms")

        return {
            'status': 'ok',
            'cached': False,
            'total': len(cls._job_ids),
            'dim': cls._dim,
            'encode_time_ms': encode_time,
            'index_time_ms': index_time,
            'model': cls.MODEL_NAME if cls._model else 'fallback',
        }

    @classmethod
    def search(cls, query_text, top_k=100):
        """
        FAISS 向量检索 —— 召回阶段
        返回: [(job_id, similarity_score), ...]
        """
        if not cls._built:
            result = cls.build_index()
            if result['status'] != 'ok':
                return []

        cls._ensure_model()

        if cls._model is not None:
            query_vec = cls._model.encode(
                [query_text],
                normalize_embeddings=True,
                show_progress_bar=False,
            ).astype(np.float32)
        else:
            query_vec = cls._fallback_embed([query_text]).astype(np.float32)

        distances, indices = cls._index.search(query_vec, top_k)

        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx >= 0 and idx < len(cls._job_ids):
                results.append((cls._job_ids[idx], float(dist)))  # dist = cosine similarity

        return results

    @classmethod
    def embed_query(cls, text):
        """单独对 query 文本 embedding（用于外部调用）"""
        cls._ensure_model()
        if cls._model is not None:
            vec = cls._model.encode(
                [text], normalize_embeddings=True, show_progress_bar=False
            )
            return vec[0]
        return cls._fallback_embed([text])[0]

    @classmethod
    def get_index_stats(cls):
        """返回索引统计信息"""
        return {
            'built': cls._built,
            'total': len(cls._job_ids),
            'dim': cls._dim,
            'model': cls.MODEL_NAME,
            'has_gpu': cls._has_faiss_gpu() if cls._built else False,
        }

    # ==================== Fallback (无 sentence-transformers 时) ====================

    @classmethod
    def _fallback_embed(cls, texts):
        """字符级 3-gram hash → 固定维向量（不依赖任何模型）"""
        dim = 128
        vecs = np.zeros((len(texts), dim), dtype=np.float32)
        for i, text in enumerate(texts):
            # n-gram hash trick
            for j in range(len(text) - 2):
                ngram = text[j:j+3]
                h = hash(ngram) % dim
                vecs[i, h] += 1.0
            # 归一化
            norm = np.linalg.norm(vecs[i])
            if norm > 0:
                vecs[i] /= norm
        return vecs

    @classmethod
    def _has_faiss_gpu(cls):
        try:
            import faiss
            return faiss.get_num_gpus() > 0
        except Exception:
            return False


# 全局单例
embedding_service = EmbeddingService()
