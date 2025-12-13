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
        # info=re.findall(r"#puser\s(\d+)(\s\d+)",self.raw_message)[0]

        self.raw_message=re.sub(r"\s+"," ",self.raw_message).strip()

        pattern = r"#puser\s+(\d+)\s+(\d+)(?:\s+(\d+))?(?:\s+(--dis))?"
        match=re.match(pattern,self.raw_message)
        if not match:
            return

        user_id=match.group(1)
        p1=match.group(2)
        p2=match.group(3)
        dis_flag=match.group(4)

        params_list=[int(p1) if p1 else 1,int(p2) if p2 else None]

        PU=PixivUser()
        paths=PU.main(user_id=user_id,params=params_list)

        if dis_flag=="--dis":
            for p in paths:
                message=f"[CQ:image,file={p}]"
                SendMessage().send_group_message(config.ADMIN_ID,self.group_id,message)
        else:
            messages=[f"[CQ:image,file={p}]" for p in paths]
            if len(messages)<=5:
                for m in messages:
                    SendMessage().send_group_message(config.ADMIN_ID,self.group_id,m)
            else:
                SendMessage().send_group_forward_message(self.group_id,messages=messages)
