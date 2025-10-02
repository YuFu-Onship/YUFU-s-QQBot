import tools.config as config
from tools.gemini import Gemini
from tools.send_message import SendMessage
import json
import random

class Poke:
    def __init__(self):
        pass
    def can_handle(self,message):
        if "sub_type" in message:
            if message["sub_type"]=="poke":
                if message["target_id"]:
                    if message["target_id"]==config.ADMIN_ID:
                        return True
    def execute(self,message):
        self.message=message
        self.user_id=self.message["user_id"]
        self.group_id=self.message["group_id"]
        try:
            self.active=self.message["raw_info"][2]["txt"]
        except:
            pass
        
        # with open(config.ROLES_PATH,mode="r",encoding="utf-8")as f:
            # self.roles=json.load(f)
        # self.current_role=config.DEFAULT_ROLE()
        # content=f"""
        # 这是一个角色扮演任务,请基于以下人设进行模拟并发言:
        # - 你的角色设定：[{self.roles[self.current_role]["name"]}:{self.roles[self.current_role]["description"]}],
        # - 你需要遵循的发言限制:请限于15字以内
        # - 你可以输出"[CQ:at,qq={self.user_id}]"的方式at"{self.active}"你的人
        # 请基于以上规则,处理以下信息:
        # {self.user_id}{self.active}你
        # """
        # response=Gemini().chat(content=content).replace(f"[CQ:at,qq={config.ADMIN_ID}]","")
        # SendMessage().send_group_message(user_id=self.message["self_id"],group_id=self.group_id,message=response)
        # true_num=random.randint(1,10)
        # if true_num<=2:
        
        if self.message["user_id"]!=config.ADMIN_ID:
            SendMessage().send_group_poke(group_id=self.group_id,target_id=self.message["user_id"])
        
        
