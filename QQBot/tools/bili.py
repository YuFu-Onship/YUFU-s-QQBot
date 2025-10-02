import os
import subprocess
import requests
from bs4 import BeautifulSoup
import tools.config as config

class Bili_Video:
    def __init__(self):
        pass
    def download_audio(self,url):
        """下载 BV 号视频音频为 mp3（仅当音频小于 10MB）"""
        audio_output_path = config.DOWN_AUDIO_PATH

        filesize = self.get_audio_filesize(url)
        if filesize is None:
            config.print_normal_info("⚠️ 无法获取文件大小,跳过下载.","BILIBILI")
            return None

        if filesize > 10 * 1024 * 1024:
            config.print_normal_info(f"✅ 音频大小 {filesize / (1024 * 1024):.2f}MB,大于 10MB,跳过下载.","BILIBILI")
            return None
        else:
            config.print_normal_info(f"🎵 音频大小 {filesize / (1024 * 1024):.2f}MB,开始下载.","BILIBILI")

        if os.path.exists(audio_output_path):
            os.remove(audio_output_path)
            
        process = subprocess.Popen([
                    "yt-dlp",
                    "-f", "bestaudio[abr<=96]",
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
                universal_newlines=True
            )
        
        for line in process.stdout:
            key_words=["Extracting URL"," Downloading video","Destination"]
            for key in key_words:
                if key in line:
                    config.print_normal_info(line.strip(),"AUDIO_DOWN")
                    
        return audio_output_path
    
    def get_audio_filesize(self,url):
        """尝试获取音频文件大小,优先 filesize,其次 filesize_approx"""
        for key in ["filesize", "filesize_approx"]:
            try:
                result = subprocess.run(
                    [
                        "yt-dlp",
                        "--simulate",  # 不下载,只获取信息
                        "-f", "bestaudio[abr<=96]",
                        "--print", key,
                        url
                    ],
                    capture_output=True,
                    text=True,
                    check=True
                )
                output = result.stdout.strip()
                if output.isdigit():
                    return int(output)
            except subprocess.CalledProcessError:
                continue
        return None


    @config.print_func_info("开始bili搜索,搜索参数是{kwargs}\n","bili搜索结束")
    def get_titles(self,keyword)->list:
        """获得搜索词条"""
        url=f"https://search.bilibili.com/all?keyword={keyword}"
        resp=requests.get(url,headers=config.HEADERS)
        if resp.status_code==200:
            search_source=(resp.text)
            # print(search_source)
            soup=BeautifulSoup(search_source,"html.parser")
            info_video_list=soup.find_all("div",class_="video-list row")[0]
            # print(len(info_video_list))
            video_list=[]
            for info_video in info_video_list:
                # print(type(info_video))
                # print(info_video)
                try:
                    info_video_card = info_video.find("div", class_="bili-video-card__info--right")
                    info_href=info_video_card.find("a")["href"]
                    info_title=info_video_card.find("h3").text.strip()
                    bv_num=info_href.replace("//www.bilibili.com/video/","").replace("/","")
                    # print(bv_num)
                    video_list.append(f"[{bv_num}]{info_title}")
                except Exception as e:
                    # config.print_error_info(e,"bv搜索出错",traceback.print_exc())
                    continue
        # print(video_list)
        return video_list

if __name__=="__main__":
    Bili_Video().get_titles("琪露诺的完美数学教室")
    pass