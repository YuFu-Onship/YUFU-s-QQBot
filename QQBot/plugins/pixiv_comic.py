from tools.pixiv_comic_download import PixivComicDownload
from tools.send_message import SendMessage
import tools.config as config
import re
class PixivComic:
    def __init__(self):
        pass
    def can_handle(self,message)->bool:
        if "raw_message" in message:
            if "#pcomic" in message["raw_message"]:
                message=message
                return True
            
    def execute(self,message):
        self.message=message
        self.group_id=self.message["group_id"]
        self.raw_message=self.message["raw_message"]
        comic_id=re.findall(r"#pcomic(.+)",self.raw_message)[0].strip()
        PCD=PixivComicDownload(comic_id)
        paths=PCD.main()
        messages=[]
        for path in paths:
            message=f"[CQ:image,file={path}]"
            messages.append(message)
        SendMessage().send_group_forward_message(self.group_id,messages=messages)