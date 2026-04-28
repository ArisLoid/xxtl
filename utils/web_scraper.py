from typing import List, Dict, Optional
import requests
from bs4 import BeautifulSoup
import feedparser
from urllib.parse import urljoin, urlparse
import re
from datetime import datetime
import time


class WebScraper:
    def __init__(self, timeout: int = 10, max_retries: int = 3):
        self.timeout = timeout
        self.max_retries = max_retries
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        }
    
    def fetch_url(self, url: str) -> Optional[str]:
        for attempt in range(self.max_retries):
            try:
                response = requests.get(
                    url,
                    headers=self.headers,
                    timeout=self.timeout,
                    allow_redirects=True
                )
                response.raise_for_status()
                response.encoding = response.apparent_encoding
                return response.text
            except requests.RequestException as e:
                if attempt == self.max_retries - 1:
                    print(f"Failed to fetch {url} after {self.max_retries} attempts: {e}")
                    return None
                time.sleep(1)
        
        return None
    
    def parse_rss(self, rss_url: str) -> List[Dict]:
        news_items = []
        
        try:
            feed = feedparser.parse(rss_url)
            
            source_name = feed.feed.get('title', 'Unknown Source')
            
            for entry in feed.entries:
                news_item = {
                    'title': entry.get('title', ''),
                    'content': entry.get('summary', '') or entry.get('description', ''),
                    'source': source_name,
                    'source_url': entry.get('link', ''),
                    'publish_date': self._parse_date(entry.get('published', '') or entry.get('updated', '')),
                    'keywords': []
                }
                
                if entry.get('tags'):
                    news_item['keywords'] = [tag.get('term', '') for tag in entry.tags]
                
                if news_item['title']:
                    news_items.append(news_item)
        
        except Exception as e:
            print(f"Error parsing RSS {rss_url}: {e}")
        
        return news_items
    
    def scrape_news_page(self, url: str, source_name: str = None) -> List[Dict]:
        news_items = []
        
        html = self.fetch_url(url)
        if not html:
            return news_items
        
        soup = BeautifulSoup(html, 'lxml')
        
        if source_name is None:
            source_name = soup.title.string if soup.title else 'Unknown Source'
        
        news_selectors = [
            ('div.news-item', 'h3 a', 'p', 'span.date'),
            ('li.news-item', 'h3 a', 'p', 'span.date'),
            ('div.article-item', 'h3 a', 'p', 'span.date'),
            ('li.article-item', 'h3 a', 'p', 'span.date'),
            ('div.item', 'h3 a', 'p', 'span.date'),
            ('li.item', 'h3 a', 'p', 'span.date'),
        ]
        
        for container_sel, title_sel, content_sel, date_sel in news_selectors:
            containers = soup.select(container_sel)
            if containers:
                for container in containers[:20]:
                    title_elem = container.select_one(title_sel)
                    if not title_elem:
                        continue
                    
                    title = title_elem.get_text(strip=True)
                    link = title_elem.get('href', '')
                    if link:
                        link = urljoin(url, link)
                    
                    content_elem = container.select_one(content_sel)
                    content = content_elem.get_text(strip=True) if content_elem else ''
                    
                    date_elem = container.select_one(date_sel)
                    publish_date = date_elem.get_text(strip=True) if date_elem else ''
                    publish_date = self._parse_date(publish_date)
                    
                    if title:
                        news_items.append({
                            'title': title,
                            'content': content,
                            'source': source_name,
                            'source_url': link,
                            'publish_date': publish_date,
                            'keywords': []
                        })
                
                if news_items:
                    break
        
        if not news_items:
            links = soup.find_all('a', href=True)
            for link in links[:50]:
                title = link.get_text(strip=True)
                href = link.get('href', '')
                
                if not title or len(title) < 5:
                    continue
                
                if href:
                    href = urljoin(url, href)
                
                if self._is_news_link(href, title):
                    news_items.append({
                        'title': title,
                        'content': '',
                        'source': source_name,
                        'source_url': href,
                        'publish_date': '',
                        'keywords': []
                    })
        
        return news_items
    
    def _is_news_link(self, url: str, title: str) -> bool:
        news_patterns = [
            r'/news/',
            r'/article/',
            r'/detail/',
            r'/content/',
            r'/info/',
            r'/show/',
            r'/view/',
            r'\.shtml',
            r'\.shtm',
            r'\.html',
            r'\.htm',
        ]
        
        for pattern in news_patterns:
            if re.search(pattern, url, re.IGNORECASE):
                return True
        
        news_keywords = ['新闻', '消息', '公告', '通知', '报道', '快讯', '专题', '要闻']
        for kw in news_keywords:
            if kw in title:
                return True
        
        return False
    
    def scrape_article_content(self, url: str) -> Optional[Dict]:
        html = self.fetch_url(url)
        if not html:
            return None
        
        soup = BeautifulSoup(html, 'lxml')
        
        title = ''
        title_selectors = ['h1.article-title', 'h1.news-title', 'h1.title', 'h1', '.article-title', '.news-title']
        for sel in title_selectors:
            elem = soup.select_one(sel)
            if elem:
                title = elem.get_text(strip=True)
                break
        
        content = ''
        content_selectors = [
            'div.article-content',
            'div.news-content',
            'div.content',
            'div.article-body',
            'div.news-body',
            'div.body',
            'article',
            '.article-content',
            '.news-content',
        ]
        
        for sel in content_selectors:
            elem = soup.select_one(sel)
            if elem:
                for script in elem.find_all(['script', 'style']):
                    script.decompose()
                content = elem.get_text(separator='\n', strip=True)
                break
        
        date = ''
        date_patterns = [
            r'\d{4}[-/年]\d{1,2}[-/月]\d{1,2}[日]?',
            r'\d{4}[-/年]\d{1,2}[-/月]',
        ]
        
        text_content = soup.get_text()
        for pattern in date_patterns:
            match = re.search(pattern, text_content)
            if match:
                date = self._parse_date(match.group())
                break
        
        return {
            'title': title,
            'content': content,
            'publish_date': date,
            'source_url': url
        }
    
    def _parse_date(self, date_str: str) -> str:
        if not date_str:
            return ''
        
        patterns = [
            (r'(\d{4})[-/年](\d{1,2})[-/月](\d{1,2})', '%Y-%m-%d'),
            (r'(\d{4})[-/年](\d{1,2})', '%Y-%m'),
        ]
        
        for pattern, fmt in patterns:
            match = re.search(pattern, date_str)
            if match:
                try:
                    if len(match.groups()) == 3:
                        year, month, day = match.groups()
                        return f"{year}-{month.zfill(2)}-{day.zfill(2)}"
                    elif len(match.groups()) == 2:
                        year, month = match.groups()
                        return f"{year}-{month.zfill(2)}"
                except (ValueError, IndexError):
                    continue
        
        return date_str[:10] if len(date_str) >= 10 else date_str
    
    def discover_rss_feeds(self, url: str) -> List[str]:
        rss_feeds = []
        
        html = self.fetch_url(url)
        if not html:
            return rss_feeds
        
        soup = BeautifulSoup(html, 'lxml')
        
        rss_selectors = [
            'link[type="application/rss+xml"]',
            'link[type="application/atom+xml"]',
            'link[type="application/rdf+xml"]',
        ]
        
        for sel in rss_selectors:
            for link in soup.select(sel):
                href = link.get('href', '')
                if href:
                    href = urljoin(url, href)
                    rss_feeds.append(href)
        
        common_rss_paths = [
            '/rss', '/rss.xml', '/feed', '/feed.xml', '/atom.xml',
            '/news/rss', '/news/feed', '/article/rss', '/article/feed',
        ]
        
        parsed_url = urlparse(url)
        base_url = f"{parsed_url.scheme}://{parsed_url.netloc}"
        
        for path in common_rss_paths:
            feed_url = urljoin(base_url, path)
            if feed_url not in rss_feeds:
                rss_feeds.append(feed_url)
        
        return rss_feeds
    
    def test_connection(self, url: str) -> bool:
        try:
            response = requests.head(
                url,
                headers=self.headers,
                timeout=5,
                allow_redirects=True
            )
            return response.status_code < 400
        except:
            return False
