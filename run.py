import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app, init_sample_data

if __name__ == '__main__':
    print('=' * 60)
    print('🔍 智能能源新闻搜索系统')
    print('=' * 60)
    print()
    print('📋 功能特性：')
    print('   ✅ 智能搜索 - 支持关键词搜索和相关性排序')
    print('   ✅ 关键词提取 - 自动提取文本关键词和实体')
    print('   ✅ 智能摘要 - 自动生成新闻和网站总结')
    print('   ✅ 网页抓取 - 支持从URL抓取新闻内容')
    print('   ✅ 数据可视化 - 搜索结果统计和图表展示')
    print()
    print('🎯 预设重点关键词：')
    print('   电力、能源、石油、天然气、煤炭、新能源、')
    print('   可再生能源、核能、水电、风电、光伏、氢能')
    print()
    print('🌐 支持的能源网站：')
    print('   国家能源局、中国石油天然气集团、中国石油化工集团、')
    print('   中国海洋石油集团、国家电网公司、中国南方电网、')
    print('   中国电力建设集团、中国能源建设集团')
    print()
    print('=' * 60)
    print('🚀 正在启动服务器...')
    print('📌 访问地址：http://localhost:5000')
    print('=' * 60)
    print()
    
    init_sample_data()
    app.run(debug=True, host='0.0.0.0', port=5000)
