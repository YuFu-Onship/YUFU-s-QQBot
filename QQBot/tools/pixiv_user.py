import random
import time
import traceback
import requests
from DrissionPage import Chromium
from bs4 import BeautifulSoup
import json
import re
import tools.config as config
from tools.pass_cf import Window_Info

def retry(max_attempts=3,delay=1,error_info="Parts"):
    """函数装饰器, 用于函数重试"""
    def decorator(func):
        def wrapper(*args,**kwargs):
            for i in range(max_attempts):
                try:
                    return func(*args,**kwargs)
                except Exception as e:
                    config.print_error_info(e,f"{i+1}/{max_attempts}_{error_info}",traceback.format_exc())
                    time.sleep(delay)
        return wrapper
    return decorator


class PixivUser:
    def __init__(self):
        with open(r"C:\Users\YUFU\OneDrive\code\QQBot2\data\cookies\cookies.json",mode="r",encoding="utf-8")as f:
            self.pixiv_cookie=json.load(f)["pixiv_DrissionPage"]
            self.headers={
                "User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0",
                "Referer": "https://www.pixiv.net/"
        }
        self.id=id
        self.path="E:/Users/YUFU/Pictures/Camera Roll/waifu"

    @config.temp_broswer_control_decorator
    def main(self,user_id,params):
        self.url=f"https://www.pixiv.net/users/{user_id}/illustrations"

        self.tab=Chromium().latest_tab
        self.tab.get(url=self.url)
        self.path="E:/Users/YUFU/Pictures/Camera Roll/waifu"
        self.mode="random"
        if params[1]:
            self.mode="target"

        target_links=[]
        if self.mode=="random":
            target_links=self.random(params[0])
        elif self.mode=="target":
            target_links=self.target(params[0],params[1])

        # 从作品详情页获得图片链接
        image_urls=[]
        for i,l in enumerate(target_links):
            config.print_normal_info(f"打开{i+1}个网页","Puser")
            href=self.get_image(l)
            if href:
                image_urls.append(href)

        # 关闭网页,下载图片
        self.tab.close()
        paths=[]
        for i,l in enumerate(image_urls):
            try:
                image_path=self.path+f"/pixiv_user_{i}.jpg"
                resp=requests.get(url=l,headers=self.headers,stream=True)
                config.print_normal_info(f"_{i+1}/{len(image_urls)}_","Puser")
                with open(image_path,mode="wb")as f:
                    for chunk in resp.iter_content(1024):
                        f.write(chunk)

                paths.append(image_path)
            except Exception as e:
                config.print_error_info(e,"Puser 图片下载出错",traceback.format_exc())
        return paths

    def random(self,num):
        """随机爬取"""
        all_links=[]
        if not num<=0:
            pages=self.get_page_num()
            steps=self.gen_step(pages=pages)
            all_links=[]
            for p in steps:
                current_links=self.url+f"?p={p}"
                self.tab.get(url=current_links)
                links=self.get_artwork()
                all_links.extend(links)
            all_links=list(set(all_links))
        target_links=random.sample(all_links,min(num,len(all_links)))
        return target_links

    def target(self,start_num,end_num):
        """时间顺序获取指定数目的图片"""
        page=[]
        start_num=max(start_num-1,0)
        s_num=min(start_num,end_num)
        e_num=max(start_num,end_num)
        num=min(e_num-s_num,20)
        s_page=(s_num+47)//48
        page.append(s_page)

        s_num=s_num%48
        e_num=s_num+num
        if e_num>=48:
            page.append(s_page+1)

        all_links=[]
        for p in page:
            current_url=self.url+f"?p={p}"
            self.tab.get(url=current_url)
            links=self.get_artwork()
            all_links.extend(links)

        all_links=list(dict.fromkeys(all_links))
        e_num=min(len(all_links),e_num)
        s_num=max(e_num-num,0)
        target_links=all_links[s_num:e_num]
        return target_links

    def get_page_num(self):
        """获得页数"""
        page=None
        for i in range(3):
            try:
                source=self.tab.html
                soup=BeautifulSoup(source,"html.parser")
                info_num=soup.find("h2",attrs={"font-size":20,"color":"text2"})
                info_art_num=info_num.parent.find("span").text

                art_num=int("".join(c for c in info_art_num if c in "0123456789"))
                page=(art_num+47)//48

                return page
            except Exception as e:
                config.print_error_info(e,f"_{i+1}/3_总数目获取失败",traceback.format_exc())
                time.sleep(3)

    def get_artwork(self):
        """get artworks link"""
        urls=[]
        def get_links():
            nonlocal urls
            source=self.tab.html
            soup=BeautifulSoup(source,"html.parser")
            for art_info in soup.find_all("li",attrs={"size":1,"offset":0}):

                a_info=art_info.find("a")
                divs=a_info.find_all("div")
                should_skip=False

                for div in divs:
                    for img_tag in div.find_all("img"):
                        img_tag.decompose()
                    div_text=div.get_text(strip=True)
                should_skip=True if "R-18" in div_text else False

                if should_skip:
                    continue
                    # break
                href_info=a_info["href"]

                href="https://www.pixiv.net"+href_info
                urls.append(href)
            config.print_normal_info(f"总条目:{len(urls)}","Puser")

        for i in range(3):
            try:
                time.sleep(2)
                get_links()
                break
            except Exception as e:
                time.sleep(2)
                config.print_error_info(e,f"_{i+1}/3_插画页错误")

        return urls

    def get_image(self,show_url):
        """获得作品详情页的图片网址"""
        self.tab.get(show_url)

        def get_link():
            time.sleep(2)
            source=self.tab.html
            soup=BeautifulSoup(source,"html.parser")
            main_info=soup.find("main")
            section_info=soup.find("section")
            figure_info=section_info.find("figure")

            try:
                a_tag=figure_info.find("a")
                # print(a_tag)
                if a_tag and a_tag.get("href"):
                    return a_tag["href"]
            except:
                self.tab.get(show_url)
                time.sleep(4)


        for i in range(3):
            self.pass_cf_shell()
            try:
                link=get_link()
                if link:
                    return link
            except Exception as e:
                config.print_error_info(e,f"_{i+1}/3_作品详情页图片获取错误",traceback.format_exc())
        return

    def gen_step(self,pages):
        """输出页面序号,最多选择5页,防止时间过长"""
        max_pages=min(pages,5)
        return random.sample(range(1,pages+1),max_pages)

    def pass_cf_shell(self):
        cf_pixiv_ele="xpath=/html/body/div[1]/div/h1"
        cf_block_ele="xpath=/html/body/div[1]/div/div[1]/div/div"

        if self.tab.ele(cf_block_ele) and self.tab.ele(cf_pixiv_ele):
            config.print_normal_info("尝试通过CF盾","Puser")

            window_location=Window_Info().window_location()
            ele_location=self.tab.ele(cf_block_ele).rect.location
            target_location=[float(window_location[0])+float(ele_location[0])+70,float(window_location[1])+float(ele_location[1])+125]
            time.sleep(5)
            Window_Info().click_location(target_location)

            while True:
                if self.tab.ele(cf_pixiv_ele):
                    time.sleep(2)
                else:
                    break


if __name__=="__main__":
    test=PixivUser()
    test.main(user_id="3904862")
