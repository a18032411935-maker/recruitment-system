"""
爬虫模块 - 数据采集基类
"""
from abc import ABC, abstractmethod


class BaseScraper(ABC):
    """爬虫基类"""

    def __init__(self, delay=2, timeout=10):
        self.delay = delay
        self.timeout = timeout
        self.session = None

    def _create_session(self):
        """创建HTTP会话"""
        import requests
        session = requests.Session()
        session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                          '(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        })
        return session

    @abstractmethod
    def search_jobs(self, keyword, city='', page=1):
        """搜索岗位"""
        pass

    @abstractmethod
    def get_job_detail(self, url):
        """获取岗位详情"""
        pass
