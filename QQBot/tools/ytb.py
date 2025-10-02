import requests
from bs4 import BeautifulSoup
import subprocess
import os
import re
from DrissionPage import ChromiumPage
import tools.config as config

class YTB_video:
    def __init__(self):
        self.headers=HEADERS={
            "User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0"
        }
        
    def download(self,url):
        """下载视频音频为 mp3（仅当音频小于 10MB）"""
        audio_output_path = config.DOWN_AUDIO_PATH
        
        if os.path.exists(audio_output_path):
            os.remove(audio_output_path)
        process=subprocess.Popen(
            [
            "yt-dlp",
            "-f", "bestaudio[ext=m4a]",
            "--extract-audio",
            "--audio-format", "mp3",
            "--no-part",
            "-o", audio_output_path,
            url
            ], 
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,  # 将 stderr 合并到 stdout
            text=True,
            bufsize=1,
            universal_newlines=True,
            )
            
        for line in process.stdout:
            key_words=["Extracting URL"," Downloading video","Destination"]
            for key in key_words:
                if key in line:
                    config.print_normal_info(line.strip(),"AUDIO_DOWN")
        
        return audio_output_path
    
    @config.print_func_info("开始ytb搜索,搜索参数是{kwargs}\n","ytb搜索结束")
    def search(self,keyword):
        search_url=f"https://www.youtube.com/results?search_query={keyword}"
        
        search_tab=ChromiumPage().latest_tab
        search_tab.get(search_url)
        
        # resp=requests.get(search_url,headers=self.headers)
        # if resp.status_code==200:
        search_source=search_tab.html
        
        search_soup=BeautifulSoup(search_source,"html.parser")
        info_items=search_soup.find_all("ytd-video-renderer",class_="style-scope ytd-item-section-renderer")
        video_list=[]
        for info_item in info_items:
            # print(info_item.text.strip())
            info_video=info_item.find("div",class_="text-wrapper style-scope ytd-video-renderer")
            info_title=info_video.find("div",id="meta").text.replace("\n","").strip()
            info_href=info_item.find("a",id="video-title")["href"]
            video_id="v="+re.findall(r'v=([a-zA-Z0-9_-]{11})',info_href)[0]
            video_list.append(f"[{video_id}]{info_title}")
        search_tab.close()
        return video_list
    
if __name__=="__main__":
    ytb=YTB_video()
    # ytb.search("yukkuri music")
    url="https://www.youtube.com/watch?v=Fxfh5jOHv8A"
    ytb.download(url)