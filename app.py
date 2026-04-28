from flask import Flask, render_template, request, jsonify, session
from flask_cors import CORS
from config import Config
from utils import KeywordExtractor, SearchEngine, Summarizer, WebScraper
from utils.search_engine import NewsItem
import uuid
import json
from datetime import datetime

app = Flask(__name__)
app.config.from_object(Config)
CORS(app)

keyword_extractor = KeywordExtractor()
search_engine = SearchEngine()
summarizer = Summarizer(sentence_count=3)
web_scraper = WebScraper()

def init_sample_data():
    sample_news = [
        {
            'id': '1',
            'title': '国家能源局发布2024年能源工作指导意见',
            'content': '国家能源局近日发布2024年能源工作指导意见，明确提出要加快推进能源绿色低碳转型，大力发展可再生能源，提升电力供应保障能力。意见指出，2024年要新增可再生能源装机容量1.8亿千瓦，其中风电和光伏装机分别达到3.5亿千瓦和6亿千瓦。同时，要加快推进新型电力系统建设，提升电力系统灵活性和调节能力。',
            'source': '国家能源局',
            'source_url': 'http://www.nea.gov.cn/2024-01/15/c_1310754321.htm',
            'publish_date': '2024-01-15',
            'keywords': ['能源', '可再生能源', '风电', '光伏', '电力系统']
        },
        {
            'id': '2',
            'title': '中国石油集团加速推进绿色转型战略',
            'content': '中国石油天然气集团有限公司近日召开2024年工作会议，强调要深入贯彻落实国家双碳战略，加快推进绿色低碳转型。集团计划在2024年投资500亿元用于新能源业务发展，重点发展光伏、风电、氢能等清洁能源领域。同时，将继续推进油气勘探开发，保障国家能源安全。',
            'source': '中国石油天然气集团',
            'source_url': 'http://www.cnpc.com.cn/cnpc/xwytt/202401/9d7f3a5b8c6d.shtml',
            'publish_date': '2024-01-20',
            'keywords': ['石油', '天然气', '新能源', '光伏', '风电', '氢能']
        },
        {
            'id': '3',
            'title': '国家电网公司推进特高压工程建设',
            'content': '国家电网公司近日宣布，2024年将加快推进特高压输电工程建设，计划投资800亿元用于特高压项目。特高压工程是构建新型电力系统的关键基础设施，能够有效解决新能源大规模并网和远距离输送问题。国家电网表示，将重点推进川渝特高压交流工程、张北-胜利特高压交流工程等项目建设。',
            'source': '国家电网公司',
            'source_url': 'http://www.sgcc.com.cn/html/sgcc/col2014070157/2024-01/25/content_112345.shtml',
            'publish_date': '2024-01-25',
            'keywords': ['电力', '特高压', '国家电网', '新能源', '电力系统']
        },
        {
            'id': '4',
            'title': '中国石化加快氢能产业布局',
            'content': '中国石油化工集团有限公司近日公布氢能产业发展规划，计划在2024-2025年投资200亿元发展氢能业务。规划显示，中国石化将重点发展绿氢生产、氢能储运、加氢站建设等领域，力争到2025年建成年产能100万吨的绿氢生产能力。同时，将积极探索氢能在交通、工业等领域的应用。',
            'source': '中国石油化工集团',
            'source_url': 'http://www.sinopec.com/news/news_detail.asp?newsid=123456',
            'publish_date': '2024-02-01',
            'keywords': ['石油', '化工', '氢能', '绿氢', '新能源']
        },
        {
            'id': '5',
            'title': '南方电网发布新型电力系统建设方案',
            'content': '中国南方电网有限责任公司近日发布《新型电力系统建设实施方案》，明确提出到2030年基本建成适应高比例新能源接入的新型电力系统。方案指出，要加快推进电网数字化智能化转型，提升电力系统调节能力和安全稳定水平。南方电网计划在2024年投资400亿元用于电网建设和改造。',
            'source': '中国南方电网',
            'source_url': 'http://www.csg.cn/csgnews/gsyw/202402/t20240210_123456.html',
            'publish_date': '2024-02-10',
            'keywords': ['电力', '南方电网', '新能源', '电力系统', '数字化']
        },
        {
            'id': '6',
            'title': '中国海油推进海上风电项目开发',
            'content': '中国海洋石油集团有限公司近日宣布，将加大海上风电项目投资力度，计划在2024年开发3个海上风电项目，总装机容量达到200万千瓦。中国海油表示，将充分发挥在海洋工程领域的技术优势，积极探索海上风电与油气田开发融合发展新模式，助力国家双碳目标实现。',
            'source': '中国海洋石油集团',
            'source_url': 'http://www.cnooc.com.cn/cnooc/news_center/news_detail.aspx?id=123456',
            'publish_date': '2024-02-15',
            'keywords': ['石油', '海洋石油', '风电', '海上风电', '新能源']
        },
        {
            'id': '7',
            'title': '国家能源集团推进煤炭清洁高效利用',
            'content': '国家能源投资集团有限责任公司近日召开煤炭清洁利用技术研讨会，强调要深入贯彻落实国家能源安全新战略，加快推进煤炭清洁高效利用。集团计划在2024年投资100亿元用于煤炭清洁利用技术研发和示范项目建设，重点发展超低排放、碳捕集利用与封存(CCUS)等技术。',
            'source': '国家能源集团',
            'source_url': 'http://www.chnenergy.com.cn/chnenergy/xwdt/gsyw/202402/t20240220_123456.html',
            'publish_date': '2024-02-20',
            'keywords': ['煤炭', '能源', '清洁利用', 'CCUS', '碳捕集']
        },
        {
            'id': '8',
            'title': '电力建设集团签约多个海外电力项目',
            'content': '中国电力建设集团有限公司近日在海外市场取得重大突破，成功签约巴基斯坦、沙特阿拉伯、埃塞俄比亚等国家的多个电力项目，合同总金额超过50亿美元。项目涵盖火电、水电、光伏、风电等多种能源类型，展示了中国电力建设企业在国际市场的竞争力。',
            'source': '中国电力建设集团',
            'source_url': 'http://www.powerchina.cn/art/2024/2/25/art_72_123456.html',
            'publish_date': '2024-02-25',
            'keywords': ['电力', '建设', '海外项目', '火电', '水电', '光伏', '风电']
        }
    ]
    
    for news_data in sample_news:
        news = NewsItem(
            id=news_data['id'],
            title=news_data['title'],
            content=news_data['content'],
            source=news_data['source'],
            source_url=news_data['source_url'],
            publish_date=news_data['publish_date'],
            keywords=news_data['keywords']
        )
        search_engine.add_news(news)

@app.route('/')
def index():
    return render_template('index.html', 
                         energy_websites=Config.ENERGY_WEBSITES,
                         key_keywords=Config.KEY_KEYWORDS)

@app.route('/api/search', methods=['POST'])
def search():
    try:
        data = request.get_json()
        query = data.get('query', '').strip()
        highlight_keywords = data.get('highlight_keywords', [])
        sources = data.get('sources', [])
        max_results = data.get('max_results', Config.MAX_SEARCH_RESULTS)
        
        if not query and not highlight_keywords:
            results = search_engine._get_all_news(sources, max_results)
        else:
            results = search_engine.search(query, highlight_keywords, sources, max_results)
        
        results_list = []
        for news in results:
            results_list.append({
                'id': news.id,
                'title': news.title,
                'content': news.content[:200] + '...' if len(news.content) > 200 else news.content,
                'full_content': news.content,
                'source': news.source,
                'source_url': news.source_url,
                'publish_date': news.publish_date,
                'keywords': news.keywords,
                'relevance_score': round(news.relevance_score, 2),
                'summary': summarizer.summarize(news.content)
            })
        
        all_keywords = []
        for news in results:
            all_keywords.extend(news.keywords)
        
        from collections import Counter
        keyword_counts = Counter(all_keywords)
        top_keywords = [{'keyword': kw, 'count': count} for kw, count in keyword_counts.most_common(20)]
        
        source_stats = {}
        for news in results:
            if news.source not in source_stats:
                source_stats[news.source] = 0
            source_stats[news.source] += 1
        
        response = {
            'success': True,
            'query': query,
            'highlight_keywords': highlight_keywords,
            'total_results': len(results),
            'results': results_list,
            'top_keywords': top_keywords,
            'source_stats': source_stats,
            'statistics': search_engine.get_statistics()
        }
        
        return jsonify(response)
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/extract_keywords', methods=['POST'])
def extract_keywords():
    try:
        data = request.get_json()
        text = data.get('text', '')
        top_k = data.get('top_k', Config.KEYWORD_EXTRACTION_LIMIT)
        highlight_keywords = data.get('highlight_keywords', [])
        
        keywords = keyword_extractor.extract_keywords(text, top_k, highlight_keywords)
        
        entities = keyword_extractor.extract_entity_keywords(text, highlight_keywords)
        
        keyword_occurrences = keyword_extractor.count_keyword_occurrences(text, highlight_keywords)
        
        response = {
            'success': True,
            'keywords': keywords,
            'entities': entities,
            'keyword_occurrences': keyword_occurrences
        }
        
        return jsonify(response)
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/summarize', methods=['POST'])
def summarize():
    try:
        data = request.get_json()
        text = data.get('text', '')
        sentence_count = data.get('sentence_count', Config.SUMMARY_SENTENCE_COUNT)
        keywords = data.get('keywords', [])
        
        summary = summarizer.summarize(text, sentence_count)
        
        key_sentences = summarizer.extract_key_sentences(text, keywords)
        
        response = {
            'success': True,
            'summary': summary,
            'key_sentences': key_sentences
        }
        
        return jsonify(response)
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/summarize_by_source', methods=['POST'])
def summarize_by_source():
    try:
        data = request.get_json()
        sources = data.get('sources', [])
        highlight_keywords = data.get('highlight_keywords', [])
        
        source_summaries = []
        
        if not sources:
            sources = search_engine.get_all_sources()
        
        for source in sources:
            news_list = search_engine.get_news_by_source(source)
            if news_list:
                summary = summarizer.summarize_by_source(news_list, source, highlight_keywords)
                source_summaries.append(summary)
        
        response = {
            'success': True,
            'source_summaries': source_summaries
        }
        
        return jsonify(response)
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/add_news', methods=['POST'])
def add_news():
    try:
        data = request.get_json()
        title = data.get('title', '').strip()
        content = data.get('content', '').strip()
        source = data.get('source', '').strip()
        source_url = data.get('source_url', '')
        publish_date = data.get('publish_date', '')
        
        if not title or not content:
            return jsonify({
                'success': False,
                'error': '标题和内容不能为空'
            }), 400
        
        keywords = keyword_extractor.extract_keywords(content, top_k=10)
        keyword_list = [kw['keyword'] for kw in keywords]
        
        news = NewsItem(
            id=str(uuid.uuid4()),
            title=title,
            content=content,
            source=source or '用户输入',
            source_url=source_url,
            publish_date=publish_date or datetime.now().strftime('%Y-%m-%d'),
            keywords=keyword_list
        )
        
        added = search_engine.add_news(news)
        
        if added:
            response = {
                'success': True,
                'message': '新闻添加成功',
                'news': {
                    'id': news.id,
                    'title': news.title,
                    'keywords': news.keywords
                }
            }
        else:
            response = {
                'success': False,
                'error': '新闻已存在'
            }
        
        return jsonify(response)
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/scrape_url', methods=['POST'])
def scrape_url():
    try:
        data = request.get_json()
        url = data.get('url', '').strip()
        source_name = data.get('source_name', '')
        
        if not url:
            return jsonify({
                'success': False,
                'error': 'URL不能为空'
            }), 400
        
        article = web_scraper.scrape_article_content(url)
        
        if not article:
            return jsonify({
                'success': False,
                'error': '无法获取网页内容'
            }), 404
        
        keywords = keyword_extractor.extract_keywords(article['content'], top_k=10)
        keyword_list = [kw['keyword'] for kw in keywords]
        
        news = NewsItem(
            id=str(uuid.uuid4()),
            title=article['title'],
            content=article['content'],
            source=source_name or '网页抓取',
            source_url=url,
            publish_date=article['publish_date'],
            keywords=keyword_list
        )
        
        search_engine.add_news(news)
        
        summary = summarizer.summarize(article['content'])
        
        response = {
            'success': True,
            'news': {
                'id': news.id,
                'title': news.title,
                'content': news.content[:300] + '...' if len(news.content) > 300 else news.content,
                'source': news.source,
                'source_url': news.source_url,
                'publish_date': news.publish_date,
                'keywords': news.keywords,
                'summary': summary
            }
        }
        
        return jsonify(response)
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    try:
        stats = search_engine.get_statistics()
        
        all_sources = search_engine.get_all_sources()
        
        response = {
            'success': True,
            'statistics': stats,
            'all_sources': all_sources,
            'energy_websites': Config.ENERGY_WEBSITES,
            'key_keywords': Config.KEY_KEYWORDS
        }
        
        return jsonify(response)
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/clear_database', methods=['POST'])
def clear_database():
    try:
        search_engine.clear_database()
        
        response = {
            'success': True,
            'message': '数据库已清空'
        }
        
        return jsonify(response)
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    init_sample_data()
    app.run(debug=True, host='0.0.0.0', port=5000)
