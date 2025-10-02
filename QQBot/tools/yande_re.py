import random
import traceback
import requests
from bs4 import BeautifulSoup
import re
import json
import tools.config as config

class Yandere:
    def __init__(self):
        self.HEADERS={
            "User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0"
        }
        self.home_url="https://yande.re/post"
        self.tag_txt="/yandere.txt"
        self.image_dir="/waifu"
    def main(self,tag):
        try:
            tag=self.create_tag(tag=tag)[0]
            images=self.choose_photo(tag)
            return images
        except Exception as e:
            config.print_error_info(error=e,info="yandere找图失败",traceback_info=traceback.print_exc())
            return []
    def get_source(self,url:str):
        resp=requests.get(url=url,headers=self.HEADERS)
        if resp.status_code==200:
            source=resp.text
        else:
            source="requests failed"
        return source
    
    def deal_home_page(self):
        source=self.get_source(self.home_url)
        print(source)

    def create_tag(self,tag):
        tag=tag.lower()
        with open(self.tag_txt,mode="r",encoding="utf-8")as f:
            tag_data=f.read()
        pattern = re.compile(fr"\d+`([^`]*{tag}[^`]*)`")
        return pattern.findall(tag_data)

    def choose_photo(self,tag:str,num:int=1):
        url=f"https://yande.re/post?tags={tag}"
        
        source=self.get_source(url=url)
        soup=BeautifulSoup(source,"html.parser")
        info_paginator=soup.find("div",id="paginator")
        info_page=info_paginator.find_all("a")
        pages=[]
        for p in info_page:
            try:
                page_num=int(p.text)
                pages.append(page_num)
            except:
                pass
        all_pages=pages[-1]
        print(pages)
        
        target_page=random.randint(1,all_pages)
        target_url=f"https://yande.re/post?page={target_page}&tags={tag}"
        page_source=self.get_source(target_url)
        page_soup=BeautifulSoup(page_source,"html.parser")
        info_post_list=page_soup.find("ul",id="post-list-posts")
        info_lis=info_post_list.find_all("li")
        
        images=[]
        for i in range(num):
            info_li=info_lis[random.randint(1,len(info_lis))]
            info_href=info_li.find_all("a")[-1]["href"]
            image_resp=requests.get(url=info_href,headers=self.HEADERS)
            image_path=self.image_dir+f"yander_{i}.jpg"
            with open(image_path,mode="wb")as f:
                f.write(image_resp.content)
            images.append(image_path)
        return images

if __name__=="__main__":
    pass
    