import json
from tools.send_message import SendMessage
import tools.config as config
import os
import re

class Admin:
    def __init__(self):
        self.commands=["/check_roles"]
        pass
    def can_handle(self,message)->bool:
        if "raw_message" in message:
            for command in self.commands:
                if command in message["raw_message"]:
                    return True
                
    def execute(self,message):
        raw_message=message["raw_message"]
        group_id=message["group_id"]
        try:
            if self.commands[0] in raw_message:

                with open(config.ROLES_PATH,mode="r",encoding="utf-8") as f:
                    roles_data=json.load(f)

                roles_txt=""

                for key in roles_data:
                    key_1=key[:1]+"_"+key[1:]
                    roles_txt+=f"{key_1}:{roles_data[key]["name"]}\n"

                SendMessage().send_group_message(config.ADMIN_ID,group_id,f"可供选择的人设有:\n{roles_txt}调用请删除_")

        except:
            pass