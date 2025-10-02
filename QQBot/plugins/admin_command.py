import json
from tools.send_message import SendMessage
import tools.config as config
import os
import re

class Admin:
    def __init__(self):
        self.commands=["/clear_msg","/set_role","/set_group","/check_temp","/clear_temp"]
        pass
    def can_handle(self,message)->bool:
        if "raw_message" in message:
            if message["user_id"]==config.ADMIN_ID:
                for command in self.commands:
                    if command in message["raw_message"]:
                        return True
    def execute(self,message):
        raw_message=message["raw_message"]
        group_id=message["group_id"]
        try:
            if self.commands[0] in raw_message:
                history_path=config.CHATHISTORY_DIR

                file_path=f"{history_path}/{group_id}.csv"
                
                os.remove(file_path)
                config.print_normal_info(info="历史记录已清除")
                SendMessage().send_group_message(user_id=config.ADMIN_ID,group_id=group_id,message="历史聊天记录已清除")
            
            if self.commands[1] in raw_message:
                role="#"+re.findall(rf"{self.commands[1]}<(.*?)\>",raw_message)[0]
                with open(config.DEFAULT_PATH,mode="r",encoding="utf-8")as f:
                    data=json.load(f)
                
                with open(config.ROLES_PATH,mode="r",encoding="utf-8")as f:
                    roles=json.load(f)
                
                if roles[role]:
                    data["default_role"]=role
                    with open(config.DEFAULT_PATH,mode="w",encoding="utf-8")as f:
                        json.dump(data,f,ensure_ascii=False,indent=4)
                    SendMessage().send_group_message(user_id=config.ADMIN_ID,group_id=group_id,message=f"人设切换为{roles[role]["name"]}")
                else:
                    SendMessage().send_group_message(user_id=config.ADMIN_ID,group_id=group_id,message="此人设不存在")
            if self.commands[2] in raw_message:
                # set_group<1>group_id

                with open(config.GROUP_PATH,mode="r",encoding="utf-8") as f:
                    group_data=json.load(f)
                mode=re.findall(rf"{self.commands[2]}<(.*?)\>",raw_message)[0]
                group_id=re.findall(rf"{self.commands[2]}<\d+>(\d+)",raw_message)[0]

                for group in group_data:
                    if str(group_id)==str(group["id"]):
                        # print(type(mode).__name__)
                        if mode=="0":
                            group["pass"]=False
                        elif mode=="1":
                            group["pass"]=True
                        else:
                            pass
                with open(config.GROUP_PATH,mode="w",encoding="utf-8") as f:
                    json.dump(group_data,f,ensure_ascii=False,indent=4)
            
            if self.commands[3] in raw_message:
                content=""
                for filename in os.listdir(config.TEMP_DIR):
                    if filename.endswith(".json"):
                        full_name=os.path.join(config.TEMP_DIR,filename)
                        try:
                            with open(full_name,mode="r",encoding="utf-8")as f:
                                data=json.load(f)
                            content+=f"{filename}:{len(data)}\n"
                        except:
                            pass
                SendMessage().send_group_message(user_id=config.ADMIN_ID,group_id=group_id,message=content)
            
            if self.commands[4] in raw_message:
                for filename in os.listdir(config.TEMP_DIR):
                    if filename.endswith(".json"):
                        full_name=os.path.join(config.TEMP_DIR,filename)
                        try:
                            with open(full_name,mode="w",encoding="utf-8")as f:
                                f.write("[]")
                        except:
                            pass
                content=f"所有操作队列已清除"
                SendMessage().send_group_message(user_id=config.ADMIN_ID,group_id=group_id,message=content)
        except:
            pass