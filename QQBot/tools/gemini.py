import re
import time
import traceback
from google import genai
from google.genai import types
import requests
import tools.config as config
import csv
from tools.history_message import HistoryMessage
# import config

class Gemini:
    def __init__(self):
        self.client = genai.Client(api_key=config.GEMINI_API_KEY)
    def chat(self,content:list)->str:
        """输入消息,输出ai回答的内容"""
        max_num=5
        i=0
        while True:
            if i<=max_num:
                try:
                    # ai_response=self.client.models.generate_content(model="gemini-2.0-flash", contents=content).text.strip()
                    ai_response=self.client.models.generate_content(model="gemini-2.5-flash-lite", contents=content).text.strip()
                    
                except Exception as e:
                    # config.print_error_info(error=e,info=f"gemini api 调用失败",traceback_info=traceback.print_exc())
                    config.print_error_info(error=e,info="gemini error",traceback_info="")
                    time.sleep(10)
                    ai_response=""
            else:
                break
            i+=1
        return ai_response
    
class ProcessMessage:
    def __init__(self):
        pass
    def process_raw_message(self,prompt_text,message)->list:
        """处理raw_message信息返回列表"""
        raw_message=message["raw_message"].replace(f"[CQ:at,qq={config.ADMIN_ID}]",f"{config.DEFAULT_ROLE_NAME}")
        group_id=message["group_id"]
        content=[]
        if "[CQ:image" in raw_message:
            raw_message=raw_message.replace("amp;","").replace("https","http")
            image_url=re.findall(r'url=([^,]+)', raw_message)[0]
            # print("图片地址是:"+image_url)
            content.append(types.Part.from_bytes(data=requests.get(url=image_url,headers=config.HEADERS).content,mime_type="image/jpeg"))
        if "[CQ:reply,id=" in raw_message:
            message_id=re.findall(r"\[CQ:reply,id=(.*?)\]",raw_message)[0]
            past_message=HistoryMessage().read_history_csv(group_id=group_id)
            try:
                for Message in past_message:
                    if not len(Message)==0:
                        if message_id==Message[2]:
                            # print("找到了引用消息")
                            content.append(f"所引用的历史消息是:[message_id:{message_id}][{Message[0]}:{Message[1]}]")
                            # print(Message[3])
                            if "[CQ:image" in Message[3]:
                                Message[3]=Message[3].replace("amp;","").replace("https","http")
                                cite_image_url=re.findall(r'url=([^,]+)',Message[3])[0]
                                # print("image_url is:"+cite_image_url)
                                content.append("所引用的消息中有图像,以下是消息中的图像:")
                                content.append(types.Part.from_bytes(data=requests.get(url=cite_image_url,headers=config.HEADERS).content,mime_type="image/jpeg"))
                            continue
            except:
                content.append("所引用的历史消息不在历史消息中")
        content.append(f"{prompt_text}[{message["sender"]["nickname"]}({message["user_id"]})]:{raw_message}")
        return content
def gemini_view():
    pass
if __name__=="__main__":
    pass