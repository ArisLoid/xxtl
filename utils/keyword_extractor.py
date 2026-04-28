import jieba
import jieba.analyse
from typing import List, Dict, Tuple
import re


class KeywordExtractor:
    def __init__(self):
        self._init_jieba()
    
    def _init_jieba(self):
        jieba.setLogLevel(jieba.logging.INFO)
    
    def extract_keywords(self, text: str, top_k: int = 20, highlight_keywords: List[str] = None) -> List[Dict]:
        if not text or not text.strip():
            return []
        
        highlight_keywords = highlight_keywords or []
        
        tfidf_keywords = jieba.analyse.extract_tags(
            text,
            topK=top_k,
            withWeight=True,
            allowPOS=('n', 'nr', 'ns', 'nt', 'nz', 'v', 'vd', 'vn', 'a', 'ad', 'an')
        )
        
        textrank_keywords = jieba.analyse.textrank(
            text,
            topK=top_k,
            withWeight=True,
            allowPOS=('n', 'nr', 'ns', 'nt', 'nz', 'v', 'vd', 'vn', 'a', 'ad', 'an')
        )
        
        combined_keywords = {}
        
        for keyword, weight in tfidf_keywords:
            if keyword not in combined_keywords:
                combined_keywords[keyword] = {'weight': 0, 'sources': []}
            combined_keywords[keyword]['weight'] += weight * 0.6
            if 'tfidf' not in combined_keywords[keyword]['sources']:
                combined_keywords[keyword]['sources'].append('tfidf')
        
        for keyword, weight in textrank_keywords:
            if keyword not in combined_keywords:
                combined_keywords[keyword] = {'weight': 0, 'sources': []}
            combined_keywords[keyword]['weight'] += weight * 0.4
            if 'textrank' not in combined_keywords[keyword]['sources']:
                combined_keywords[keyword]['sources'].append('textrank')
        
        for keyword, data in combined_keywords.items():
            if keyword in highlight_keywords:
                data['is_highlight'] = True
                data['weight'] *= 2
            else:
                data['is_highlight'] = False
        
        for keyword, data in combined_keywords.items():
            data['frequency'] = text.lower().count(keyword.lower())
        
        sorted_keywords = sorted(
            combined_keywords.items(),
            key=lambda x: x[1]['weight'],
            reverse=True
        )[:top_k]
        
        result = []
        for keyword, data in sorted_keywords:
            result.append({
                'keyword': keyword,
                'weight': round(data['weight'], 4),
                'frequency': data['frequency'],
                'is_highlight': data.get('is_highlight', False),
                'sources': data['sources']
            })
        
        return result
    
    def extract_entity_keywords(self, text: str, highlight_keywords: List[str] = None) -> Dict[str, List[str]]:
        if not text or not text.strip():
            return {'organizations': [], 'locations': [], 'products': [], 'highlighted': []}
        
        highlight_keywords = highlight_keywords or []
        
        org_patterns = [
            r'[\u4e00-\u9fa5]{2,}(?:集团|公司|局|部|委员会|协会|研究院|研究所|大学)',
            r'[\u4e00-\u9fa5]{2,}(?:能源|电力|石油|天然气|煤炭|电网|核电|水电|风电|光伏)',
        ]
        
        loc_patterns = [
            r'[\u4e00-\u9fa5]{2,}(?:省|市|区|县|州|地区)',
            r'[北京|上海|天津|重庆|河北|山西|辽宁|吉林|黑龙江|江苏|浙江|安徽|福建|江西|山东|河南|湖北|湖南|广东|广西|海南|四川|贵州|云南|陕西|甘肃|青海|内蒙古|新疆|西藏|宁夏|香港|澳门|台湾]',
        ]
        
        product_patterns = [
            r'(?:石油|天然气|煤炭|电力|新能源|可再生能源|核能|水电|风电|光伏|氢能|太阳能|风能|地热能|生物质能)',
            r'(?:原油|成品油|汽油|柴油|煤油|润滑油|沥青|石蜡)',
            r'(?:LNG|CNG|LPG|页岩气|煤层气|可燃冰)',
        ]
        
        organizations = []
        for pattern in org_patterns:
            matches = re.findall(pattern, text)
            organizations.extend(matches)
        
        locations = []
        for pattern in loc_patterns:
            matches = re.findall(pattern, text)
            locations.extend(matches)
        
        products = []
        for pattern in product_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            products.extend(matches)
        
        highlighted = []
        for keyword in highlight_keywords:
            if keyword.lower() in text.lower():
                highlighted.append(keyword)
        
        return {
            'organizations': list(set(organizations)),
            'locations': list(set(locations)),
            'products': list(set(products)),
            'highlighted': list(set(highlighted))
        }
    
    def count_keyword_occurrences(self, text: str, keywords: List[str]) -> Dict[str, int]:
        if not text or not text.strip():
            return {kw: 0 for kw in keywords}
        
        result = {}
        text_lower = text.lower()
        
        for keyword in keywords:
            result[keyword] = text_lower.count(keyword.lower())
        
        return result
