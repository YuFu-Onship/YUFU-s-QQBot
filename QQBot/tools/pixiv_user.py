import random
import time
import traceback
import requests
from DrissionPage import Chromium
from bs4 import BeautifulSoup
import json
import re
from tqdm import tqdm
import tools.config as config
from tools.pass_cf import Window_Info

class PixivUser:
    def __init__(self):
        with open(config.COOKIES_PATH,mode="r",encoding="utf-8")as f:
            self.pixiv_cookie=json.load(f)["pixiv_DrissionPage"]
            self.headers={
                "User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0",
                "Referer": "https://www.pixiv.net/"
        }
        self.id=id
        self.path=config.WAIFU_DIR

    @config.temp_broswer_control_decorator
    def main(self,user_id,num:int=1):
        url=f"https://www.pixiv.net/users/{user_id}/illustrations"
        
        self.tab=Chromium().latest_tab
        self.tab.get(url=url)
        self.path=config.WAIFU_DIR
        
        pages=self.get_art_num()
        num=int(num)
        steps=self.gen_step(num=num,pages=pages)
        
        try:
            all_links=[]
            target_links=[]
            last_links=""
            for p in range(len(steps[0])):
                current_links=url+f"?p={steps[0][p]}"
                if current_links!=last_links:
                    self.tab.get(url=current_links)
                    while True:
                        try:
                            page_source=self.tab.html
                            links=self.get_artwork(source=page_source)
                            # print(links)
                            for link in links:
                                all_links.append(link)
                            break
                        except:
                            time.sleep(10)

                    # for l in target_page_links:
                    #     target_links.append(l)
                
                last_links=current_links
            
            if len(all_links)<=num:
                num=len(all_links)
            
            target_links=random.sample(all_links,num)
            
            # 获得图片地址
            image_urls=[]
            cf_pixiv_ele="xpath=/html/body/div[1]/div/h1"
            cf_block_ele="xpath=/html/body/div[1]/div/div[1]/div/div"
            
            for i in range(len(target_links)):
                # 通过cf盾
                if self.tab.ele(cf_block_ele) and self.tab.ele(cf_pixiv_ele):
                    window_location=Window_Info().window_location()
                    ele_location=self.tab.ele(cf_block_ele).rect.location
                    target_location=[float(window_location[0])+float(ele_location[0])+70,float(window_location[1])+float(ele_location[1])+90+35]
                    # print(target_location)
                    time.sleep(5)
                    Window_Info().click_location(target_location)
                    while True:
                        if self.tab.ele(cf_pixiv_ele):
                            time.sleep(2)
                        else:
                            break
                try:
                    show_url=target_links[i]
                    # self.tab.get(show_url)
                    href=self.get_image(show_url)
                    image_urls.append(href)
                except Exception as e:
                    config.print_error_info(e,"获取图片地址失败")
            
            self.tab.close()
            
            paths=[]
            for i in range(len(image_urls)):
                try:
                    
                    image_path=self.path+f"/pixiv_user_{i}.jpg"
                    resp=requests.get(url=image_urls[i],headers=self.headers,stream=True)
                    
                    total_size_in_bytes = int(resp.headers.get('content-length', 0))
                    config.print_normal_info(f"pixiv user download {i}th image. ")
                    with tqdm(total_size_in_bytes,unit="iB",unit_scale=True)as process_bar:
                        with open(image_path,mode="wb")as f:
                            for chunk in resp.iter_content(1024):
                                # process_bar.update(len(chunk))
                                f.write(chunk)
                    paths.append(image_path)
                except Exception as e:
                    config.print_error_info(e,"PixivUser 图片下载出错",traceback.print_exc())
            return paths
        except Exception as e:
            config.print_error_info(e,"pixiv_user 运行出错",traceback.print_exc())
            self.tab.close()
    
    def get_art_num(self):
        """获得页数"""
        for _ in range(3):
            try:
                source=self.tab.html
                soup=BeautifulSoup(source,"html.parser")
                info_num=soup.find("h2",attrs={"font-size":20})
                info_art_num=info_num.parent.find("span").text
                art_num_text=""
                for c in info_art_num:
                    if c in "0123456789":
                        art_num_text+=c
                art_num=int(art_num_text)
                
                page=art_num//48
                last_num=art_num%48
                if last_num>0:
                    page+=1
                return page
            except Exception as e:
                config.print_error_info(e,"user find pages error",traceback.print_exc())
                time.sleep(5)
    
    def get_artwork(self,source):
        """get artworks link"""
        urls=[]
        soup=BeautifulSoup(source,"html.parser")
        arts_info=soup.find_all("li",attrs={"size":1,"offset":0})
        for art_info in arts_info:
            href_info=art_info.find("a")["href"]
            href="https://www.pixiv.net"+href_info
            urls.append(href)
        return urls
    
    def get_image(self,show_url):
        """return image url"""
        for _ in range(3):
            try:
                self.tab.get(show_url)
                source=self.tab.html
                soup=BeautifulSoup(source,"html.parser")
                main_info=soup.find("main")
                figure_info=main_info.find("figure")
                href=figure_info.find("a")["href"]
                return href
            except:
                # config.print_normal_info("图片页url获取失败,尝试刷新网页","PixivUser")
                # self.tab.refresh()
                time.sleep(2)
    
    def gen_step(self,num,pages):
        """input pages and request num, output target page and image num in every target page"""
        max_pages=5 if num>=5 else num
        page_list=[]
        # for _ in range(max_pages):
        #     page_list.append(random.randint(1,pages))
        # page_list=sorted(page_list)
        
        nums=[0 for i in range(len(page_list))]
        # x=0
        # for _ in range(num):
        #     x=0 if x==len(page_list) else x
        #     nums[x]=int(nums[x])+1
        #     x+=1
        for i in range(num):
            page_list.append(random.randint(1,int(pages)))
        page_list=sorted(page_list)
        return [page_list,nums]

if __name__=="__main__":
    test=PixivUser()
    test.main(user_id="3904862")