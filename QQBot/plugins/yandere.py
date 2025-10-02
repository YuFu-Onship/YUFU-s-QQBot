import re
from tools.yande_re import Yandere
import tools.config as config
from google import genai
from tools.web_search import Search
from tools.send_message import SendMessage
import traceback

class YandeRE:
    def __init__(self):
        pass
    def can_handle(self,message):
        if "raw_message" in message:
            raw_message=message["raw_message"]
            if"#来点" in raw_message:
                return True
    def execute(self,message):
        self.message=message
        self.raw_message=self.message["raw_message"]
        self.group_id=self.message["group_id"]
        tag=re.findall(r"来点(.*)",self.raw_message)[0]
        # tag=self.__gen_tag(cont=tag).replace("\n","")
        
        Y=Yandere()
        images=Y.main(tag=tag)
        if len(images)>0:
            for img in images:
                content=f"[CQ:image,file={img}]"
                SendMessage().send_group_message(user_id=config.ADMIN_ID,group_id=self.group_id,message=content)            
        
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