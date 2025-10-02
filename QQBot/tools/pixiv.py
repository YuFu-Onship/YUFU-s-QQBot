import time
import traceback
from DrissionPage import ChromiumPage
from lxml import etree
from bs4 import BeautifulSoup
import json
import random
import requests
import tools.config as config
from tools.pass_cf import Window_Info
from enum import Enum
from tqdm import tqdm
class MODE(Enum):
    ALL=""
    SAFE="mode=safe&"
    ADULT="mode=r18&"

class Pixiv:
    def __init__(self,tag,pixiv_mode=1):
        self.tag=tag
        self.mode=self.__get_mode(mode_num=pixiv_mode)

        with open(config.COOKIES_PATH,mode="r",encoding="utf-8")as f:
            self.pixiv_cookie=json.load(f)["pixiv_DrissionPage"]
            self.headers={
            "User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0",
            "Referer": "https://www.pixiv.net/"
        }
        self.pixiv_url=f"https://www.pixiv.net/tags/{self.tag}/artworks?{self.mode.value}"
        self.target_photo_path=f"{config.TEMP_PHOTO_DIR}/pixiv.jpg"

        self.MAX_RETRY=3
        self.retry_count=0
    
    def __get_mode(self,mode_num):
        if mode_num==1:
            mode=MODE.SAFE
        elif mode_num==2:
            mode=MODE.ADULT
        elif mode_num==3:
            mode=MODE.ALL
        else:
            mode=MODE.SAFE
        return mode

    @config.temp_broswer_control_decorator
    def main(self,num:int=1):
        self.tab=ChromiumPage().latest_tab
        self.tab.set.cookies(cookies=self.pixiv_cookie)
        try:
            # 打开搜索结果第一页
            self.tab.get(url=self.pixiv_url+"p=1")

            @func_try_decorator(4)
            def get_num_and_page():
                """get all artworks num and pages"""
                search_html_source=self.tab.html
                all_num=self.__get_artworks_num(search_html_source)
                if all_num==0:
                    return "这个词条下的作品数目是0"
                all_pages=self.__compute_pages_num(all_num=all_num)
                return [all_num,all_pages]    
            
            num_and_pages=get_num_and_page()
            
            steps=self.gen_step(num,num_and_pages[1])
            
            all_links=[]
            last_link=""
            for i in range(len(steps[0])):
                current_link=self.pixiv_url+f"p={steps[0][i]}"
                if current_link!=last_link:
                    self.tab.get(current_link)
                last_link=current_link
                links=self.__get_links()
                
                for link in links:
                    link=f"https://www.pixiv.net{link}"
                    all_links.append(link)
            
            num=len(all_links) if len(all_links)<=num else num
            target_links=random.sample(all_links,num)
            
            image_urls=[]
            def pass_cf():
                self.tab.get(url=link_url)
                
                cf_pixiv_ele="xpath=/html/body/div[1]/div/h1"
                cf_block_ele="xpath=/html/body/div[1]/div/div[1]/div/div"
                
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
            
            @self.func_try_decorator(3,5,"get image url failed~")
            def get_image_url():
                image_url=self.__get_image_url()
                image_urls.append(image_url)
                
            for link_url in target_links:
                pass_cf()
                get_image_url()

            self.tab.close()
            
            paths=[]
            for iu in range(len(image_urls)):
                image_path=self.__get_photo(image_urls[iu],iu)
                paths.append(image_path)
            return paths
            
        except Exception as e:
            config.print_error_info(e,"pixiv run error",traceback.print_exc())
            self.tab.close()
            return ["error", "抱歉哦,尝试多次后,没能获取合适的图片(✿◠‿◠)"]

    
    # @config.print_func_info("开始从pixiv获得图片页数","图片页数获得完毕")
    def __get_artworks_num(self,html_source)->int:
        """获得图片页数"""
        try:
            soup=BeautifulSoup(html_source,"html.parser")
            section_infos=soup.findAll("section")
            for section_info in section_infos:
                try:
                    html=etree.HTML(str(section_info))
                    all_num_info=html.xpath("//section/div[1]/div/div/div/div")[0]
                    html_code=etree.tostring(all_num_info).decode("utf-8")
                    all_num=int(BeautifulSoup(html_code,'html.parser').text.replace(",",""))
                except:
                    pass
        except:
            html=etree.HTML(html_source)
            all_num_info=html.xpath("/html/body/div[1]/div[2]/div/div[3]/div/div/div[1]/div/div[1]/div[2]/span[1]")[0]
            html_code=etree.tostring(all_num_info).decode("utf-8")
            all_num=int(BeautifulSoup(html_code,'html.parser').text.replace(",",""))
            pass
        return all_num
    
    def __compute_pages_num(self,all_num):
        """进入总作品数目,返回总页数"""
        pages=1 if 1<=all_num<=60 else (all_num//60 if all_num//60==0 else all_num//60+1)    
        pages=999 if pages>=999 else pages
        return pages
    
    def __target_page_num(self,pages)->int:
        """返回目标页"""
        return random.randint(1,pages)
    
   
    # @config.print_func_info("开始从pixiv获得目标页面的网址","目标网址获得完毕")
    def __target_search_page(self,html_source,num=1)->list:
        """获得目标的网址"""
        soup=BeautifulSoup(html_source,"html.parser")
        section_infos=soup.findAll("section")
        for section_info in section_infos:
            try:
                html=etree.HTML(str(section_info))
                items_info=html.xpath("//section/div/div/ul")[0]
                target_num=random.sample(range(1,len(items_info)),num)
                ul_html=etree.tostring(items_info).decode("utf-8")
            except:
                pass
            
        hrefs=[]
        for i in target_num:
            atag_html=etree.HTML(ul_html)
            a_tag=atag_html.xpath(f"//li[{i}]/div/div[1]/div/a")[0]
            href=a_tag.attrib["href"]
            hrefs.append(f"https://www.pixiv.net{href}")
        return hrefs
    

    # @config.print_func_info("开始从pixiv的目标页面获得图片地址","图片地址获得完毕")
    def __artwork_page(self,html_source):
        """获得图片网址"""
        soup=BeautifulSoup(html_source,"html.parser")
        figure_infos=soup.find_all("figure")
        for figure_info in  figure_infos:
            try:
                artwork_href_html=etree.HTML(str(figure_info))
                artwork_a_tag=artwork_href_html.xpath("//figure/div/div/div/a")[0]
                artwork_href=artwork_a_tag.attrib["href"]
                photo_dict={
                    "href":artwork_href
                }
                return photo_dict
            except:
                continue
    
    
    def __get_photo(self,url,num):
        """下载图片"""
        resp=requests.get(url=url,headers=self.headers,stream=True)        
        image_path=config.WAIFU_DIR+f"/pixiv_image_{num}.jpg"
        config.print_normal_info(f"Pixiv 正在下载第 {num} 张图","Pixiv")
        
        total_size_in_bytes = int(resp.headers.get('content-length', 0))
        with tqdm(total_size_in_bytes,unit="iB",unit_scale=True) as process_bar:
            with open(image_path,mode="wb")as f:
                for chunk in resp.iter_content(1024):
                    # process_bar.update(len(chunk))
                    f.write(chunk)
        return image_path
    
    def __get_links(self):
        """get artwork links in a page"""
        for _ in range(3):
            try:
                source=self.tab.html
                soup=BeautifulSoup(source,"html.parser")
                info_sections=soup.find_all("section")
                
                links=[]
                for info_section in info_sections:
                    try:
                        info_lis=info_section.find_all("li")
                        for info_li in info_lis:
                            info_href=info_li.find("a")["href"]
                            links.append(info_href)
                    except:
                        pass
                    # time.sleep(100000)
                return links
            except Exception as e:
                config.print_error_info(e,"get image page link error")
                time.sleep(5)
    
    def __get_image_url(self):
        """return image url"""
        for _ in range(3):
            try:
                source=self.tab.html
                soup=BeautifulSoup(source,"html.parser")
                main_info=soup.find("main")
                figure_info=main_info.find("figure")
                href=figure_info.find("a")["href"]
                return href
            except Exception as e:
                config.print_error_info(e,"get image url wrong",traceback.print_exc())
                time.sleep(1)
            continue
    
    def gen_step(self,num,pages):
        """input pages and request num, output target page and image num in every target page"""
        max_pages=num
        page_list=[]
        for _ in range(max_pages):
            page_list.append(random.randint(1,pages))
        page_list=sorted(page_list)
        
        nums=[0 for i in range(len(page_list))]
        x=0
        for _ in range(num):
            x=0 if x==len(page_list) else x
            nums[x]=int(nums[x])+1
            x+=1
        return [page_list,nums]
    
    def func_try_decorator(self,max_try=3,sleep_time=5,error_info="none"):
        """重试函数装饰器"""
        def decorator(func):
            def wrapper(*args,**kwargs):
                for _ in range(max_try):
                    try:
                        result=func(*args,**kwargs)
                        return result
                    except Exception as e:
                        config.print_error_info(e,error_info)
                        time.sleep(sleep_time)
            return wrapper
        return decorator


def func_try_decorator(max_try=3,sleep_time=5,error_info="error"):
    """重试函数装饰器"""
    def decorator(func):
        def wrapper(*args,**kwargs):
            for _ in range(max_try):
                try:
                    result=func(*args,**kwargs)
                    return result
                except Exception as e:
                    config.print_error_info(e,error_info)
                    time.sleep(sleep_time)
        return wrapper
    return decorator

if __name__=="__main__":
    pixiv=Pixiv("锐锐")
    pixiv.main()