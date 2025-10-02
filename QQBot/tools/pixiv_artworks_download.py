import time
import requests
from DrissionPage import Chromium, ChromiumPage
from bs4 import BeautifulSoup
import json
from tqdm import tqdm
import tools.config as config

class PixivArtworksDownload:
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
        self.path="E:/Users/YUFU/Pictures/Camera Roll/waifu"
        
        self.click_read_buttom()
        hrefs=self.get_hrefs()
        self.tab.close()
        config.print_normal_info("PixivArtworks start dowmload")
        paths=self.download_img(hrefs=hrefs)
        return paths
        
    def click_read_buttom(self):
        """点击<查看全部>按钮"""
        for _ in range(4):
            try:
                source=self.tab.html
                soup=BeautifulSoup(source,"html.parser")
                buttons_info=soup.find_all("button")
                for button_info in buttons_info:
                    if "查看全部" in button_info.text.strip():
                        target_button=button_info
                        break
                target_xpath="xpath=/html"+self.get_bs4_xpath(target_button)
                self.tab.ele(target_xpath).click()
                break
            except:
                time.sleep(3)
    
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
    
    def get_hrefs(self):
        hrefs=[]
        for _ in range(5):
            try:
                full_page_source=self.tab.html
                full_page_soup=BeautifulSoup(full_page_source,"html.parser")
                presentation_info=full_page_soup.find("div",role="presentation")
                filtered=[tag for tag in presentation_info if tag.find("a")]
                for tag in filtered:
                    href=tag.find("a")["href"]
                    hrefs.append(href)
                if len(hrefs)==1:
                    hrefs=[]
                    time.sleep(5)
                else:
                    break
            except:
                time.sleep(5)
        return hrefs
    
    def download_img(self,hrefs):
        paths=[]
        for i in range(len(hrefs)):
            try:
                path=self.path+f"/pixiv_artworks_{i}.jpg"
                config.print_normal_info(f"PixivArtworks download {path}")
                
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
                config.print_error_info(e,"PixivArtworks download error")
        return paths
    
if __name__=="__main__":
    Test=PixivArtworksDownload(132707674)
    Test.main()