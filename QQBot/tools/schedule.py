import json
import time
from threading import Thread
import tools.config as config
from tools.send_message import SendMessage
from datetime import datetime

class Schedule:
    def __init__(self):
        self.schedule_task_path=config.SCHEDULE_PATH
        
    def main(self,current_time):
        self.current_time=current_time
        task_data=self.read_task()
        messages,task_data=self.check_task(task_data)
        self.save_task(task_data)
        for task in messages:
            SendMessage().send_group_message(user_id=config.ADMIN_ID,group_id=task[0],message=task[1])
        
    def read_task(self):
        """
        读取task文件
        [
            [date,group_id,content],
            ["2025-08-17 21:42",1232131,"叫nya起来喝茶"]
        ]
        """
        try:
            with open(self.schedule_task_path,mode="r",encoding="utf-8")as f:
                task_data=json.load(f)
                return task_data
        except Exception as e:
            with open(self.schedule_task_path,mode="w",encoding="utf-8")as f:
                f.write("[]")
            print(e)
    
    def save_task(self,task_data):
        """保存task"""
        with open(self.schedule_task_path,mode="w",encoding="utf-8")as f:
            json.dump(task_data,f,ensure_ascii=False,indent=4)
    
    def check_task(self, task_data):
        """检查task是否符合"""
        messages = []
        current_min = self.current_time

        new_task_data = []
        for task in task_data:
            # print(f"{task[0]}\n{current_min}")
            if task[0] == current_min:
                # 命中 → 生成消息
                messages.append([task[1],task[2]])
                
                # message = self.build_message(group_id=task[1], task_message=task[2])
                # messages.append(message)
            else:
                # 未命中 → 保留
                new_task_data.append(task)

        return messages, new_task_data
    
    def build_message(self,group_id,task_message):
        """build a task mesaage for ai"""
        message={
            "self_id":config.ADMIN_ID,
            "user_id":config.ADMIN_ID,
            "message_type":"group",
            "sender":{
                "user_id":config.ADMIN_ID,
                "nickname":"来自系统的自动提醒",
                "card":"",
                "role":"owner"
            },
            "raw_message":f"这是一条来自系统的自动通知,以下是定时任务信息:{task_message}.",
            "group_id":group_id,
            "notice_type":""
        }
        return message
    
    def add_schedule(self,schedule):
        task_data=self.read_task()
        task_data.append(schedule)
        self.save_task(task_data)


if __name__=="__main__":
    T=Schedule()
    T.main()