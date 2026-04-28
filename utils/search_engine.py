from typing import List, Dict, Optional
import re
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class NewsItem:
    id: str
    title: str
    content: str
    source: str
    source_url: str
    publish_date: Optional[str] = None
    keywords: List[str] = field(default_factory=list)
    relevance_score: float = 0.0
    summary: Optional[str] = None


class SearchEngine:
    def __init__(self):
        self.news_database: Dict[str, NewsItem] = {}
        self.index: Dict[str, List[str]] = {}
    
    def add_news(self, news: NewsItem) -> bool:
        if news.id in self.news_database:
            return False
        
        self.news_database[news.id] = news
        self._index_news(news)
        return True
    
    def _index_news(self, news: NewsItem):
        index_text = f"{news.title} {news.content} {' '.join(news.keywords)}"
        
        words = self._tokenize(index_text)
        
        for word in words:
            if word not in self.index:
                self.index[word] = []
            if news.id not in self.index[word]:
                self.index[word].append(news.id)
    
    def _tokenize(self, text: str) -> List[str]:
        import jieba
        words = jieba.lcut_for_search(text)
        return [w.lower() for w in words if len(w) >= 2 and not w.isspace()]
    
    def search(self, 
               query: str, 
               highlight_keywords: List[str] = None,
               sources: List[str] = None,
               max_results: int = 50) -> List[NewsItem]:
        if not query or not query.strip():
            return self._get_all_news(sources, max_results)
        
        highlight_keywords = highlight_keywords or []
        
        query_words = self._tokenize(query)
        
        matching_news_ids = set()
        
        for word in query_words:
            if word in self.index:
                if not matching_news_ids:
                    matching_news_ids = set(self.index[word])
                else:
                    matching_news_ids = matching_news_ids.intersection(set(self.index[word]))
        
        if not matching_news_ids and query_words:
            for word in query_words:
                if word in self.index:
                    matching_news_ids.update(self.index[word])
        
        results = []
        for news_id in matching_news_ids:
            news = self.news_database.get(news_id)
            if news:
                if sources and news.source not in sources:
                    continue
                
                relevance = self._calculate_relevance(news, query, highlight_keywords)
                news.relevance_score = relevance
                results.append(news)
        
        results.sort(key=lambda x: x.relevance_score, reverse=True)
        
        return results[:max_results]
    
    def _calculate_relevance(self, news: NewsItem, query: str, highlight_keywords: List[str]) -> float:
        score = 0.0
        
        query_lower = query.lower()
        title_lower = news.title.lower()
        content_lower = news.content.lower()
        
        if query_lower in title_lower:
            score += 50
        
        if query_lower in content_lower[:200]:
            score += 30
        
        if query_lower in content_lower:
            score += 20
        
        for keyword in highlight_keywords:
            kw_lower = keyword.lower()
            if kw_lower in title_lower:
                score += 25
            if kw_lower in content_lower[:200]:
                score += 15
            if kw_lower in content_lower:
                score += 10
            
            if kw_lower in [k.lower() for k in news.keywords]:
                score += 15
        
        title_count = title_lower.count(query_lower)
        content_count = content_lower.count(query_lower)
        score += min(title_count * 5, 25) + min(content_count * 2, 20)
        
        return min(score, 100)
    
    def _get_all_news(self, sources: List[str] = None, max_results: int = 50) -> List[NewsItem]:
        results = []
        for news in self.news_database.values():
            if sources and news.source not in sources:
                continue
            results.append(news)
        
        results.sort(key=lambda x: x.publish_date or '', reverse=True)
        return results[:max_results]
    
    def get_news_by_source(self, source: str) -> List[NewsItem]:
        results = []
        for news in self.news_database.values():
            if news.source == source:
                results.append(news)
        
        results.sort(key=lambda x: x.publish_date or '', reverse=True)
        return results
    
    def get_all_sources(self) -> List[str]:
        sources = set()
        for news in self.news_database.values():
            sources.add(news.source)
        return sorted(list(sources))
    
    def search_by_keywords(self, 
                           keywords: List[str], 
                           highlight_keywords: List[str] = None,
                           sources: List[str] = None,
                           max_results: int = 50) -> List[NewsItem]:
        if not keywords:
            return self._get_all_news(sources, max_results)
        
        highlight_keywords = highlight_keywords or []
        
        matching_news_ids = set()
        
        for keyword in keywords:
            kw_lower = keyword.lower()
            for news_id, news in self.news_database.items():
                if kw_lower in [k.lower() for k in news.keywords]:
                    matching_news_ids.add(news_id)
                elif kw_lower in news.title.lower():
                    matching_news_ids.add(news_id)
                elif kw_lower in news.content.lower():
                    matching_news_ids.add(news_id)
        
        results = []
        for news_id in matching_news_ids:
            news = self.news_database.get(news_id)
            if news:
                if sources and news.source not in sources:
                    continue
                
                relevance = self._calculate_relevance(news, ' '.join(keywords), highlight_keywords)
                news.relevance_score = relevance
                results.append(news)
        
        results.sort(key=lambda x: x.relevance_score, reverse=True)
        
        return results[:max_results]
    
    def get_statistics(self) -> Dict:
        source_stats = {}
        for source in self.get_all_sources():
            source_stats[source] = len(self.get_news_by_source(source))
        
        return {
            'total_news': len(self.news_database),
            'total_sources': len(self.get_all_sources()),
            'source_distribution': source_stats,
            'indexed_terms': len(self.index)
        }
    
    def clear_database(self):
        self.news_database.clear()
        self.index.clear()
