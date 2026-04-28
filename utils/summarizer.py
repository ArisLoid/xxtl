from typing import List, Dict, Optional
from collections import Counter
import re


class Summarizer:
    def __init__(self, sentence_count: int = 3):
        self.sentence_count = sentence_count
    
    def summarize(self, text: str, sentence_count: int = None) -> str:
        if not text or not text.strip():
            return ""
        
        sentence_count = sentence_count or self.sentence_count
        
        sentences = self._split_sentences(text)
        
        if len(sentences) <= sentence_count:
            return ''.join(sentences)
        
        word_scores = self._calculate_word_scores(text)
        
        sentence_scores = self._score_sentences(sentences, word_scores)
        
        top_sentences = sorted(
            sentence_scores.items(),
            key=lambda x: (x[1], -x[0]),
            reverse=True
        )[:sentence_count]
        
        top_sentences.sort(key=lambda x: x[0])
        
        summary = ''.join([sentences[i] for i, _ in top_sentences])
        
        return summary
    
    def _split_sentences(self, text: str) -> List[str]:
        pattern = r'([。！？\.!?]+)'
        
        parts = re.split(pattern, text)
        
        sentences = []
        for i in range(0, len(parts) - 1, 2):
            if parts[i].strip():
                sentence = parts[i].strip() + parts[i + 1]
                sentences.append(sentence)
        
        if len(parts) % 2 == 1 and parts[-1].strip():
            sentences.append(parts[-1].strip())
        
        return sentences
    
    def _calculate_word_scores(self, text: str) -> Dict[str, float]:
        import jieba
        
        words = jieba.lcut(text)
        
        stopwords = self._get_stopwords()
        words = [w for w in words if w not in stopwords and len(w) > 1]
        
        word_freq = Counter(words)
        
        if not word_freq:
            return {}
        
        max_freq = max(word_freq.values())
        
        word_scores = {}
        for word, freq in word_freq.items():
            word_scores[word] = freq / max_freq
        
        return word_scores
    
    def _score_sentences(self, sentences: List[str], word_scores: Dict[str, float]) -> Dict[int, float]:
        import jieba
        
        sentence_scores = {}
        
        for idx, sentence in enumerate(sentences):
            words = jieba.lcut(sentence)
            score = 0.0
            relevant_words = 0
            
            for word in words:
                if word in word_scores:
                    score += word_scores[word]
                    relevant_words += 1
            
            if relevant_words > 0:
                sentence_scores[idx] = score / relevant_words
            else:
                sentence_scores[idx] = 0.0
            
            sentence_length = len(sentence)
            if 10 <= sentence_length <= 50:
                sentence_scores[idx] *= 1.2
            elif sentence_length > 50:
                sentence_scores[idx] *= 0.8
        
        return sentence_scores
    
    def _get_stopwords(self) -> set:
        return {
            '的', '了', '是', '在', '有', '和', '就', '不', '人', '都', '一', '一个',
            '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看',
            '好', '自己', '这', '那', '他', '她', '它', '们', '这个', '那个', '什么',
            '怎么', '为什么', '哪', '哪里', '谁', '多少', '几', '啊', '吧', '呢', '吗',
            '呀', '哇', '哦', '嗯', '哈', '哎', '唉', '了', '着', '过', '被', '把',
            '让', '给', '向', '从', '对', '跟', '和', '与', '或', '及', '等', '等等',
            '但', '然而', '不过', '只是', '只有', '除非', '如果', '假如', '即使', '虽然',
            '尽管', '不管', '无论', '还是', '或者', '以及', '及其', '等等', '之类',
            '什么', '怎么', '怎样', '为什么', '哪', '哪里', '谁', '多少', '几',
            '能够', '可以', '会', '要', '想', '希望', '愿意', '敢', '肯', '必须',
            '应该', '应当', '得', '需要', '可能', '也许', '大概', '大约', '几乎',
            '已经', '正在', '将要', '曾经', '曾经', '一直', '总是', '从来', '永远',
            '都', '全', '所有', '一切', '每', '各', '任何', '有些', '有的', '一些',
            '许多', '很多', '不少', '很少', '几乎', '将近', '将近', '大约', '大概',
            '左右', '上下', '前后', '内外', '之间', '之中', '之内', '之外', '以外',
            '以上', '以下', '以内', '以外', '以前', '以后', '之前', '之后', '上面',
            '下面', '里面', '外面', '左边', '右边', '前面', '后面', '旁边', '对面',
            '这里', '那里', '哪里', '这儿', '那儿', '哪儿', '这边', '那边', '哪边'
        }
    
    def extract_key_sentences(self, text: str, keywords: List[str]) -> List[Dict]:
        if not text or not text.strip() or not keywords:
            return []
        
        sentences = self._split_sentences(text)
        
        key_sentences = []
        
        for sentence in sentences:
            found_keywords = []
            for keyword in keywords:
                if keyword in sentence:
                    found_keywords.append(keyword)
            
            if found_keywords:
                key_sentences.append({
                    'sentence': sentence,
                    'keywords': found_keywords,
                    'keyword_count': len(found_keywords)
                })
        
        key_sentences.sort(key=lambda x: x['keyword_count'], reverse=True)
        
        return key_sentences
    
    def summarize_by_source(self, 
                            news_list: List, 
                            source_name: str,
                            highlight_keywords: List[str] = None) -> Dict:
        if not news_list:
            return {
                'source': source_name,
                'news_count': 0,
                'summary': '',
                'key_topics': [],
                'keywords': [],
                'sentiment': 'neutral'
            }
        
        highlight_keywords = highlight_keywords or []
        
        all_text = ' '.join([news.title + '。' + news.content for news in news_list])
        
        summary = self.summarize(all_text, sentence_count=5)
        
        all_keywords = []
        for news in news_list:
            all_keywords.extend(news.keywords)
        
        keyword_counter = Counter(all_keywords)
        top_keywords = [kw for kw, _ in keyword_counter.most_common(10)]
        
        key_topics = self._extract_topics(news_list, highlight_keywords)
        
        sentiment = self._analyze_sentiment(news_list)
        
        return {
            'source': source_name,
            'news_count': len(news_list),
            'summary': summary,
            'key_topics': key_topics,
            'keywords': top_keywords,
            'sentiment': sentiment,
            'highlighted_keywords': [kw for kw in highlight_keywords if kw in all_keywords]
        }
    
    def _extract_topics(self, news_list: List, highlight_keywords: List[str]) -> List[Dict]:
        topics = []
        
        highlight_occurrences = Counter()
        for news in news_list:
            for keyword in highlight_keywords:
                if keyword in news.title or keyword in news.content:
                    highlight_occurrences[keyword] += 1
        
        for keyword, count in highlight_occurrences.most_common():
            related_news = []
            for news in news_list:
                if keyword in news.title or keyword in news.content:
                    related_news.append({
                        'title': news.title,
                        'url': news.source_url,
                        'date': news.publish_date
                    })
            
            topics.append({
                'topic': keyword,
                'mention_count': count,
                'related_news': related_news[:5]
            })
        
        return topics
    
    def _analyze_sentiment(self, news_list: List) -> str:
        positive_words = [
            '增长', '增加', '提升', '提高', '发展', '进步', '成功', '突破', '创新',
            '领先', '优势', '盈利', '收益', '利润', '增长', '扩张', '扩展', '繁荣',
            '积极', '正面', '良好', '优秀', '出色', '卓越', '强劲', '旺盛', '稳定'
        ]
        
        negative_words = [
            '下降', '减少', '降低', '下跌', '衰退', '亏损', '损失', '问题', '困难',
            '挑战', '风险', '危机', '下跌', '下滑', '收缩', '萎缩', '低迷', '疲软',
            '负面', '消极', '不利', '严峻', '紧张', '波动', '不稳定', '下降'
        ]
        
        positive_count = 0
        negative_count = 0
        
        for news in news_list:
            text = news.title + news.content
            for word in positive_words:
                if word in text:
                    positive_count += 1
            for word in negative_words:
                if word in text:
                    negative_count += 1
        
        if positive_count > negative_count * 1.2:
            return 'positive'
        elif negative_count > positive_count * 1.2:
            return 'negative'
        else:
            return 'neutral'
