from tools.pixiv_user import PixivUser
from tools.send_message import SendMessage
import tools.config as config
import re
class PixivUserArts:
    def __init__(self):
        pass
    def can_handle(self,message)->bool:
        if "raw_message" in message:
            if "#puser" in message["raw_message"]:
                message=message
                return True
    
    def execute(self,message):
        self.message=message
        self.group_id=self.message["group_id"]
        self.raw_message=self.message["raw_message"]
        info=re.findall(r"#puser\s(\d+)(\s\d+)",self.raw_message)[0]
        PU=PixivUser()
        user_id=info[0]
        num=info[1]
        paths=PU.main(user_id=user_id,num=num)
        messages=[]
        for path in paths:
            message=f"[CQ:image,file={path}]"
            messages.append(message)
        SendMessage().send_group_forward_message(self.group_id,messages=messages)