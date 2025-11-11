from datetime import date, timedelta
from arxiv_crawler import ArxivScraper

project_name = "Any_Project"
today = date.today().strftime("%Y-%m-%d")
category_whitelist = []
keywords = []
output_dir = f"./{project_name}" + f"{today}"
scraper = ArxivScraper(
    date_from=today,
    date_until=today,
    category_blacklist=[],
    category_whitelist=category_whitelist,
    optional_keywords=keywords,
    output_dir=output_dir,
    trans_to="zh-CN",
    proxy=None
)
scraper.fetch_update()
scraper.to_markdown()
scraper.to_csv(csv_config=dict(delimiter="\t"))
# 今天获取的md，是否为空，如果非空，加入到"./{project_name}/fetched"

# 还需要一个能把所以fetched论文放在一起的文件，xlsx和md，以便给LLM读取

"""
按照不同的关键词，建立不同数据库
每日更新，完成汇总
支持通过临时设定关键词，创建临时数据库，获取临时论文信息
arxiv_crawler.py需支持接收参数output_dir
"""
class CustomizedScrawler(object):
    def __init__(self) -> None:
        pass