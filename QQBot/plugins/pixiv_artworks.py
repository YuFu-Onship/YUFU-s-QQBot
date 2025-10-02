from tools.pixiv_artworks_download import PixivArtworksDownload
from tools.send_message import SendMessage
import tools.config as config
import re
class PixivComic:
    def __init__(self):
        pass
    def can_handle(self,message)->bool:
        if "raw_message" in message:
            if "#parts" in message["raw_message"]:
                message=message
                return True
            
    def execute(self,message):
        self.message=message
        self.group_id=self.message["group_id"]
        self.raw_message=self.message["raw_message"]
        comic_id=re.findall(r"#parts(.+)",self.raw_message)[0].strip()
        PAD=PixivArtworksDownload(comic_id)
        paths=PAD.main()
        messages=[]
        for path in paths:
            message=f"[CQ:image,file={path}]"
            messages.append(message)
        SendMessage().send_group_forward_message(self.group_id,messages=messages)