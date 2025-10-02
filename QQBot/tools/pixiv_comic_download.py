import time
import requests
from DrissionPage import Chromium, ChromiumPage
from bs4 import BeautifulSoup
from lxml import etree
import json
from tqdm import tqdm
import tools.config as config
class PixivComicDownload:
    def __init__(self,id):
        with open(config.COOKIES_PATH,mode="r",encoding="utf-8")as f:
            self.pixiv_cookie=json.load(f)["pixiv_DrissionPage"]
            self.headers={
                "User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0",
                "Referer": "https://www.pixiv.net/"
            }
        self.id=id
    
    @config.temp_broswer_control_decorator
    def main(self):
        self.tab=ChromiumPage().latest_tab
        self.url=f"https://www.pixiv.net/artworks/{self.id}"
        self.tab.get(url=self.url)
        self.path=config.WAIFU_DIR

        self.click_read_article()
        
        while True:
            new_page_source=self.tab.html
            new_soup=BeautifulSoup(new_page_source,"html.parser")
            new_page_ele=new_soup.find("div",class_="charcoal-token")
            if new_page_ele:
                break
            else:
                time.sleep(5)
        time.sleep(5) 
        new_source=self.tab.html
        
        hrefs=self.deal_child_page(new_source)
        self.tab.close()
        config.print_normal_info("PixivComic start dowmload")
        paths=self.download_img(hrefs=hrefs)
        return paths
    
    def click_read_article(self):
        """点击<阅读作品>按钮"""
        for _ in range(3):
            try:
                source=self.tab.html
                soup=BeautifulSoup(source,"html.parser")
                buttons_info=soup.find_all("button")
                for button_info in buttons_info:
                    if '阅读作品' in button_info.text.strip():
                        target_button=button_info
                        break
                target_xpath="xpath=/html"+self.get_bs4_xpath(target_button)
                self.tab.ele(f"{target_xpath}").click()
                break
            except:
                time.sleep(3)
    
    def deal_child_page(self,source):
        hrefs=[]
        soup=BeautifulSoup(source,"html.parser")
        child_eles=soup.find_all("div",class_="charcoal-token")
        for child_ele in child_eles:
            atags=child_ele.find_all("a")
            try:
                for atag in atags:
                    href=atag["href"]
                    if "i.pximg.net/img-original" in href:
                        hrefs.append(href)
            except:
                pass
        return hrefs

    def get_bs4_xpath(self,element):
        """通过bs4获得目标xpath路径"""
        path = []
        while element.name!="html":
            siblings = [sib for sib in element.parent.find_all(element.name,recursive=False)]
            if len(siblings) == 1:
                path.append(f"{element.name}")
            else:
                index = siblings.index(element) + 1
                path.append(f"{element.name}[{index}]")
            element = element.parent
        return '/' + '/'.join(reversed(path))
    
    def download_img(self,hrefs):
        paths=[]
        for i in range(len(hrefs)):
            try:
                path=self.path+f"/pixiv_comic_{i}.jpg"
                config.print_normal_info(f"PixivComic download {path}")
                
                resp=requests.get(url=hrefs[i],headers=self.headers,stream=True)
                total_size_in_bytes = int(resp.headers.get('content-length', 0))
                block_size=1024
                
                with tqdm(total_size_in_bytes,unit="iB",unit_scale=True)as process_bar:
                    with open(path,mode="wb")as f:
                        for chunk in resp.iter_content(block_size):
                            # process_bar.update(len(chunk))
                            f.write(chunk)
                paths.append(path)
            except Exception as e:
                config.print_error_info(e,"PixivComic download error")
        return paths
            
if __name__=="__main__":
    # test=PixivComicDownload(129797111)
    # test.main()
    pass