import asyncio
import os
import requests
import ast
import random
import re
import traceback
from bs4 import BeautifulSoup
import tools.config as config
from google import genai
from tools.web_search import Search
from tools.send_message import SendMessage
from concurrent.futures import ThreadPoolExecutor,as_completed

class ZeroChan:
    def __init__(self):
        self.pattern=r"#来\s*(\d*)\s*张\s*(\S+)"
        pass
    def can_handle(self,message):
        if "raw_message" in message:
            raw_message=message["raw_message"]
            check=re.fullmatch(self.pattern,raw_message) is not None
            if check:
                return True
            
    def execute(self,message):
        self.message=message
        self.raw_message=self.message["raw_message"]
        self.headers={"User-Agent":"My Chat Robot - RaddityCyan"}
        # self.headers=config.HEADERS
        self.image_path=f"{config.TEMP_PHOTO_DIR}\\zero_chan.jpg"
        self.group_id=self.message["group_id"]
        
        matches=re.findall(self.pattern,self.raw_message)[0]
        # print(matches)
        num=matches[0]
        tag=matches[1]
        tag=self.__gen_tag(cont=tag).replace("\n","")
        

        num=1 if num=="" else num
        num=int(float(num)//1)
        num=1 if num<1 else num
        num=20 if num>20 else num

        tag=self.gen_tag(tag=tag)
        self.send_image(tag=tag,num=num)
    
    @config.temp_func_queue(name="zerochan")
    def send_image(self,tag,num):
        messages=[]
    
        for i in range(num):
            config.print_normal_info(info=f"tag:{tag} process:{i+1}/{num}")
            try:
                image_path=config.WAIFU_DIR+f"/zerochan_{i}.jpg"
                image_content=self.__get_image(tag=tag,num=num)
                with open(image_path,mode="wb")as f:
                    f.write(image_content)
                
                content=f"[CQ:image,file={image_path}]"
                if num<=5:
                    SendMessage().send_group_message(user_id=config.ADMIN_ID,group_id=self.group_id,message=content)
                else:
                    messages.append(content)
            except:
                continue
        if num>5:
            SendMessage().send_group_forward_message(group_id=self.group_id,messages=messages)
        
    
    def gen_tag(self,tag):
        url=f"https://www.zerochan.net/search?q={tag}"
        response=requests.get(url=url,headers=config.HEADERS)
        soup=BeautifulSoup(response.text,"html.parser")
        title=soup.find("title").text
        tag=re.search(r"(.*?)-.*?",title)[0].replace("-","").replace("'","").strip() if "-" in title else title
        return tag
        
    @config.print_func_info(start_message="开始找图,进入参数是{kwargs}",end_message="zerochan找图函数运行结束")
    def __get_image(self,tag,num=1):
        """获得zerochan上的图片并返回图片地址"""


        try:
            image_url=f"https://www.zerochan.net/{tag}?s=random&json"
            image_resp=requests.get(url=image_url,headers=self.headers)
        except Exception as e:
            config.print_error_info(error=e,info="zerochan网址请求失败",traceback_info=traceback.format_exc())
        
        try:
            result_json=ast.literal_eval(image_resp.text)
            image_num=0
            items=result_json["items"]
            id_num=items[image_num]["id"]
        except:
            # except_url=f"https://www.zerochan.net/{tag}?json"
            # except_resp=ast.literal_eval(requests.get(url=except_url,headers=self.headers).text)
            # # print(except_resp)
            # items=except_resp["items"]
            # id_num=random.choice(items)["id"]
            return 
        
        try:
            formats=["png","jpg","gif"]
            for form in formats:
                full_image_url=f"https://static.zerochan.net/.full.{id_num}.{form}"

                full_image_resp=requests.get(url=full_image_url,headers=self.headers)
                if not "<head><title>404 Not Found</title></head>"in full_image_resp.text:
                    return full_image_resp.content
                    # image_path=config.WAIFU_DIR+f"/zerochan_"
                    # with open(image_path,mode="wb") as f:
                        # f.write(full_image_resp.content)
        except Exception as e:
            config.print_error_info(error=e,info=f"zerochan尝试从网页请求图像失败..",traceback_info=traceback.format_exc())    
    
    @config.print_func_info(start_message="开始生成tag,进入参数是{kwargs}",end_message="tag生成结束")
    def __gen_tag(self,cont)->str:
        """用于生成Tag"""
        client = genai.Client(api_key=config.GEMINI_API_KEY)
        request=f"""
                你是人工智能 Gemini,请根据以下信息生成对应的 Tag,仅输出 Tag,不要包含多余信息。
                规则：  
                1. 如果话题较宽泛，直接输出该话题的英文名。例如：
                - "战锤" → "warhammer"  
                - "东方" → "touhou"  
                2. 如果包含角色名称：
                - 如果你知道角色的全名，直接输出对应的英文名,输出结果一定是英文名。例如：
                    - "灵梦" → "reimu"  
                    - "幽幽子" / "uuz" → "yuyuko"
                    - 一定要输出全名,有空格的地方保留空格
                - 有时候需要联想一下,比如baka,可能指的就是cirno,其他词同理
                - 如果你不知道角色的全名,或者遇到某些别称，使用 `$search<关键词>` 来搜索互联网上的内容，直到获取准确的全名。例如：
                    - `$search<咲夜>` 以获取其全名。  
                - **一旦获得全名，最终的输出只包含 Tag,不包含 `$search` 调用信息。**  
                现在请处理：{cont}"""
        response_text=""
        search_text=""
        while True:
            request+=f"以下是搜索结果:{search_text}"
            response = client.models.generate_content(
                model="gemini-2.0-flash", 
                contents=request
                )
            response_text=response.text
            if "$search<" in response_text:
                @config.temp_broswer_control_decorator
                def search():
                    pattern=r"\$search\<(.*?)\>"
                    match=re.search(pattern,response_text)
                    keyword=match.group(1)
                    searcher=Search()
                    return str(searcher.bing_search_tab(keyword=keyword))
                search_text=search()
                response_text=response.text
            else:
                return response_text