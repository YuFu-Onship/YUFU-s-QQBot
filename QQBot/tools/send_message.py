from email import message
import requests
# from tools.yukkuri_voice import Aquestalk

class SendMessage:
    def __init__(self):
          pass
    def send_group_message(self,user_id:int,group_id:int,message:str)->None:
        """发送群组消息"""
        requests.post("http://localhost:3000/send_group_msg",json={
            "user_id":user_id,
            "group_id":group_id,
            "message":message
        })
    def send_group_poke(self,group_id,target_id):
         """发送群组poke"""
         requests.post("http://localhost:3000/send_poke",json={
            "user_id":target_id,
            "group_id":group_id,
        })
    def send_group_forward_message(self,group_id,messages:list):
        nodes=[]
        for message in messages:
            content={
                    "type": "node",
                    "data": {
                        "name":"USER",
                        "uin":0000000000,
                         "content": f"{message}"
                         }
                }
            nodes.append(content)

        requests.post("http://localhost:3000/send_group_forward_msg", json={
                "group_id": group_id,
                "messages": nodes
            })
    def send_group_forward_message_test(self,group_id,messages):
        nodes=[]
        for message in messages:
            content={
                    "type": "node",
                    "data": {
                        "name":message[0],
                        "uin":message[1],
                        "content": message[2]
                         }
                }
            nodes.append(content)

        requests.post("http://localhost:3000/send_group_forward_msg", json={
                "group_id": group_id,
                "messages": nodes
            })
        
    def delete_group_message(self,message_id):
            """撤回群组消息"""
            requests.post("http://localhost:3000/delete_msg", json={
                "message_id":message_id
            })
    def send_yukkuri_voice(self,user_id,group_id,text):
        path=f"[CQ:record,file={(Aquestalk().save_sound(text))}]"
        self.send_group_message(user_id,group_id,path)

if __name__=="__main__":
    text="[CQ:image,file=E:\\Downloads\\mu.jpg]"
    messages=[
        ["6666",000000000,text],
        ]
    SendMessage().send_group_forward_message_test(group_id=12344543,messages=messages)
    pass
    