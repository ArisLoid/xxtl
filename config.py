import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'energy-search-secret-key-2024'
    DEBUG = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'
    
    # 能源网站配置
    ENERGY_WEBSITES = {
        '国家能源局': 'http://www.nea.gov.cn',
        '中国石油天然气集团': 'http://www.cnpc.com.cn',
        '中国石油化工集团': 'http://www.sinopec.com',
        '中国海洋石油集团': 'http://www.cnooc.com.cn',
        '国家电网公司': 'http://www.sgcc.com.cn',
        '中国南方电网': 'http://www.csg.cn',
        '中国电力建设集团': 'http://www.powerchina.cn',
        '中国能源建设集团': 'http://www.ceec.net.cn'
    }
    
    # 重点关键词
    KEY_KEYWORDS = ['电力', '能源', '石油', '天然气', '煤炭', '新能源', '可再生能源', '核能', '水电', '风电', '光伏', '氢能']
    
    # 搜索配置
    MAX_SEARCH_RESULTS = 50
    KEYWORD_EXTRACTION_LIMIT = 20
    
    # 摘要配置
    SUMMARY_SENTENCE_COUNT = 3
    
    # 静态文件配置
    STATIC_FOLDER = 'static'
    TEMPLATE_FOLDER = 'templates'
