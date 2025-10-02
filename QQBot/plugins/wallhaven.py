import re
from tools.wallhaven import Wallhaven
import tools.config as config
from tools.send_message import SendMessage

class WallHavenSend:
    def __init__(self):
        # self.pattern=r"#壁纸<"
        self.pattern=r"#壁纸\s*(\d*)\s*张\s*(\S+)"
    def can_handle(self,message):
        if "raw_message" in message:
            raw_message=message["raw_message"]
            # check=re.fullmatch(self.pattern,raw_message) is not None
            # if check:
            #     return True
            if "#壁纸" in raw_message:
                return True

        
    @config.temp_func_queue(name="wallheaven")
    def execute(self,message):
        self.message=message
        self.raw_message=self.message["raw_message"]
        self.raw_message=self.raw_message.replace(" ","%20")
        self.group_id=self.message["group_id"]
        
        matches=re.findall(self.pattern,self.raw_message)[0]
        num=int(float(matches[0])//1)
        tag=matches[1].replace("\n","")
        if num<=0:
            num=1
        if num>=20:
            num=20
        config.print_normal_info(info=f"wallhaven函数运行,tag={tag},num={num}")
        wh=Wallhaven()
        
        if num<5:
            for _ in range(num):
                image_path=wh.main(keyword=tag)
                content=f"[CQ:image,file={image_path[0]}]"
                SendMessage().send_group_message(user_id=config.ADMIN_ID,group_id=self.group_id,message=content)
        else:
            if str(self.message["user_id"])==str(config.ADMIN_ID):
                messages=[]
                image_paths=wh.main(keyword=tag,search_num=num)
                for path in image_paths:
                    message=f"[CQ:image,file={path}]"
                    messages.append(message)
                SendMessage().send_group_forward_message(group_id=self.group_id,messages=messages)
                    