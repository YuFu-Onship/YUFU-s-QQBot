import random
import requests
from bs4 import BeautifulSoup
import tools.config as config
import re
import time
from tqdm import tqdm

class Wallhaven:
    def __init__(self):
        self.HEADERTS={
            "User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0"
        }
        self.path=config.WAIFU_DIR
        pass
    

    def main(self,keyword,search_num=1):
        url=f"https://wallhaven.cc/search?q={keyword}&purity=100&sorting=favorites&order=desc&ai_art_filter=1"
        url_1=url+"&page=1"
        source=self.get_source(url=url_1)
        soup=BeautifulSoup(source,"html.parser")
        info_main=soup.find("main",id="main")
        
        # 获得作品数目并计算页数
        info_listing_header=info_main.find("header",class_="listing-header").text
        num=int(re.search(r"[\d,]+",info_listing_header).group().replace(",",""))
        config.print_normal_info(f"{keyword}下的图片数目为:{num}",func="wallhaven")
        if search_num>=num:
            search_num=num
        pages=self.compute_pages(num,24)
        

        href_list=[]
        last_target_page=0
        # 获取图像页链接
        for i in range(search_num):
            # 获得目标页
            target_page=random.randint(1,pages)
            if last_target_page!=target_page:
                # 到目标页
                if target_page==1:
                    page_source=source
                else:
                    page_url=url+f"&page={target_page}"
                    page_source=self.get_source(url=page_url)
                
                page_soup=BeautifulSoup(page_source,"html.parser")
                info_page_main=page_soup.find("main",id="main")
                info_thumbs=info_page_main.find("div",id="thumbs")
                info_lis=info_thumbs.find_all("li")
                
                for li in info_lis:
                    try:
                        info_a=li.find_all("a")[0]
                        href=info_a["href"]
                        if "https://wallhaven.cc/w/"in href:
                            href_list.append(href)
                    except:
                        pass
            last_target_page=target_page
        
        
        image_page_urls=random.sample(href_list,search_num)
        
        #开始获取图像
        image_paths=[]
        for i in range(len(image_page_urls)):
            image_page_url=image_page_urls[i]
            # 进入图像页面
            # image_page_url=random.choice(href_list)
            # print(image_page_url)
            
            image_page_source=self.get_source(url=image_page_url)
            image_soup=BeautifulSoup(image_page_source,"html.parser")
            info_image_main=image_soup.find("main",id="main")
            info_img=info_image_main.find("img",id="wallpaper")
            image_url=info_img["src"]
            
            # print(image_url)
            # download image
            suffix=re.search(r"\.\w+$",image_url).group()
            
            image_path=self.path+"/wallhaven"+f"_{i}"+suffix
            
            for _ in range(3):
                try:
                    image_resp=requests.get(url=image_url,headers=self.HEADERTS,stream=True)
                    total_size_in_bytes = int(image_resp.headers.get('content-length', 0))
                    with tqdm(total_size_in_bytes,unit="iB",unit_scale=1024) as p:
                        with open(image_path,mode="wb")as f:
                            for chunk in image_resp.iter_content(1024):
                                # p.update(len(chunk))
                                f.write(chunk)
                    continue
                except:
                    time.sleep(10)
            try:
                image_paths.append(image_path)
                config.print_normal_info(info=f"tag:{keyword},process:{i+1}/{search_num}",func="wallhaven")
            except:
                pass
            
        return image_paths
    
    def get_source(self,url):
        resp=requests.get(url=url,headers=self.HEADERTS)
        if resp.status_code==200:
            return resp.text
    def compute_pages(self,m,n):
        page=m//n
        if m%n==0:
            pass
        else:
            page+=1
        return page
        
if __name__=="__main__":
    w=Wallhaven()
    w.main(keyword="touhou")
    pass
