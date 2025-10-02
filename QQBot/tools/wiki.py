import requests
from bs4 import BeautifulSoup
import tools.config as config

class Wiki:
    def __init__(self):
        pass
    
    def get_part(self,keyword):
        search_url=f"https://zh.wikipedia.org/wiki/{keyword}"
        resp=requests.get(url=search_url,headers=config.HEADERS)

        # with open("wiki_search.html",mode="w",encoding="utf-8")as f:
        #     f.write(resp.text)

        resp.encoding="utf-8"

        # 使用 BeautifulSoup 解析 HTML
        try:
            soup = BeautifulSoup(resp.text,'html.parser')
            # 获取所有直接在主内容区域的 <p> 标签（避免抓到侧边栏、脚注等）
            content_div = soup.find('div',id='mw-content-text')
            paragraphs = content_div.find_all('p')
            # 提取文字内容

            result_list=[f"从wiki获得的总段落数是{len(paragraphs)}",[]]
            for idx, p in enumerate(paragraphs):
                text = p.get_text(strip=True)
                if text:
                    result_list[1].append(f"[段落{idx+1}] {text}")
        except:
            result_list=[f"出错了,可能是搜索词的问题",[]]
        return result_list
    
    def get_wiki_title(self,keyword):
        """返回wiki title"""
        url=f"https://zh.wikipedia.org/w/index.php?fulltext=1&search={keyword}&ns0=1"
        resp=requests.get(url=url,headers=config.HEADERS)
        html_source=resp.text
        soup=BeautifulSoup(html_source,"html.parser")

        info_body_content=soup.find("div",id="bodyContent")
        info_search_results=info_body_content.find("ul",class_="mw-search-results")
        info_tags=info_search_results.find_all("li")
        title_list=[]
        for tag in info_tags:
            try:
                info_headind=tag.find("div",class_="mw-search-result-heading")
                title_list.append(info_headind.text)
            except:
                pass
        return title_list