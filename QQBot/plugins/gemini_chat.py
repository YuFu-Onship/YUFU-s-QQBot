import json
import os
import re
import threading
import datetime
import time
import tools.config as config
from tools.history_message import HistoryMessage
from tools.gemini import Gemini,ProcessMessage
from tools.yukkuri_voice import Aquestalk
from tools.send_message import SendMessage
from tools.web_search import Search,ImageSearch
from tools.bili import Bili_Video
from tools.ytb import YTB_video
from tools.pixiv import Pixiv
from tools.wiki import Wiki
from tools.news_paper import ReadArticle
from tools.schedule import Schedule

class GeminiChat:
    def __init__(self):
        self.roles_path=config.ROLES_PATH
    
    def can_handle(self,message)->bool:
        self.message=message
        self.roles=self.__load_roles()
        
        if "raw_message" in message:
            raw_message=message["raw_message"]
            
            # print(f"历史消息是:{self.raw_message}")
            if f"[CQ:at,qq={config.ADMIN_ID}]" in raw_message:
                self.current_role=config.DEFAULT_ROLE()
                return True
            else:
                for role in self.roles:
                    if role in raw_message:
                        self.current_role=role
                        return True
        else:
            pass
                        
    def execute(self,message):
        self.group_id=message["group_id"]
        self.message=message
        self.raw_message=self.message["raw_message"]
        past_message=self.__load_history_message()
        ai_response=self.__ai_response(past_message=past_message,question=self.raw_message).replace(f"{self.current_role}","").replace(f"{self.current_role}voice","")
        ai_response=ai_response.replace(f"{self.current_role}","").replace(f"{self.current_role}voice","")
        send_message=SendMessage()
        if self.current_role+"voice" in self.raw_message:
            send_message.send_group_message(config.ADMIN_ID,self.group_id,self.__voice_generation(ai_response))
        response_list=ai_response.split("||")
        for response in response_list:
            if response.strip()=="":
                pass
            else:
                send_message.send_group_message(config.ADMIN_ID,self.group_id,message=response.strip())
    
    def __load_roles(self)->dict:
        """加载角色字典"""
        with open (self.roles_path,mode="r",encoding="utf-8")as f:
            return json.load(f)
        
    def __load_history_message(self):
        """加载历史消息"""
        return HistoryMessage().read_history_csv(group_id=self.message["group_id"])
    
    @config.print_func_info(start_message="开始合成油库里语音",end_message="油库里语音合成成功")
    def __voice_generation(self,cont)->str:
        """生成油库里语音并返回CQ码"""
        return f"[CQ:record,file={(Aquestalk().save_sound(cont))}]"
    
    
    @config.print_func_info(start_message="开始生成ai消息回复",end_message="ai生成消息发送完毕")
    def __ai_response(self,past_message,question)->str:
        """生成ai回复"""
        gemini=Gemini()
        current_time="现在的系统时间是:"+datetime.datetime.now().strftime("%Y年%m月%d日%H时%M分")
        with open(f"{config.GEMINI_PLUGINS_DIR}/func_description.txt",mode="r",encoding="utf-8")as f:
            func_description=f.read()
        prompt_text = str([
            f"{current_time}",
            "这是一个角色扮演任务,请基于以下人设进行模拟并发言:",
            f"- 你的角色设定：[{self.roles[self.current_role]["name"]}{self.roles[self.current_role]["description"]}]",
            f"- 你可以使用的功能：{self.roles[self.current_role]["limit"]}（某些情况下可突破限制）",
            f"- 近期消息记录:[{past_message}]",
            f"- 你可以调用的api功能:{func_description}",
            f"- 当面发言的用户名是:[{self.message["sender"]["nickname"]}],用户id是:{self.message["sender"]["user_id"]}",
            f"- 请基于以上规则,处理以下信息:"
        ])
        
        # print(prompt_text)
        
        result_text=""
        
        self.message["raw_message"]=self.message["raw_message"].replace(f"{self.current_role}","")
        content=ProcessMessage().process_raw_message(prompt_text=prompt_text,message=self.message)
        
        while True:
            
            content.append(result_text)
            result_text=""
            
            ai_response = gemini.chat(content=content)
            ai_response = ai_response.replace(f"[CQ:at,qq={config.ADMIN_ID}]","").replace(f"{self.current_role}","")

            # print(ai_response)

            # 用正则捕获 $func_name
            pattern = r"\$([a-zA-Z_]+)<"
            func_names = re.findall(pattern, ai_response)
            func_list = list(set(func_names))
            if not len(func_list)==0:
                config.print_normal_info(str(func_list),"FUNC CALL")
            config.print_normal_info(ai_response,"AI_RESPONSE")
            # -----------------------------------------
            # 定义所有功能表（pattern -> 处理函数）
            # -----------------------------------------
            
            @config.temp_broswer_control_decorator
            def pixiv_handler(ai_response):
                tag= re.search(r"\$pixiv<([^>]+)>", ai_response)[1]
                mode = int(re.findall(r"\$pixivmode<([^>]+)>", ai_response)[0]) if "$pixivmode" in ai_response else 1
                num = int(re.findall(r"\$pixivnum<([^>]+)>", ai_response)[0]) if "$pixivnum" in ai_response else 1

                def pixiv_logic(tag, mode, num, forward:bool=False):
                    P = Pixiv(tag=tag, pixiv_mode=mode)
                    paths = P.main(num)
                    messages = [f"[CQ:image,file={path}]" for path in paths]
                    if forward:
                        SendMessage().send_group_forward_message(self.group_id, messages)
                    else:
                        for message in messages:
                            SendMessage().send_group_message(user_id=config.ADMIN_ID, group_id=self.group_id, message=message)

                forward = (mode == 2 or num >= 5)
                num = min(num, 20)
                threading.Thread(target=pixiv_logic, args=(tag, mode, num, forward,)).start()
                return ""

            def voice_handler(ai_response):
                voice_text = re.findall(r"\$voice<([^>]+)>",ai_response)[0]
                SendMessage().send_group_message(
                    user_id=config.ADMIN_ID,
                    group_id=self.group_id,
                    message=f"[CQ:record,file={(Aquestalk().save_sound(voice_text))}]"
                )
                return ""

            def delete_msg_handler(ai_response):
                match=re.findall(r"\$delete_msg<([^>]+)>",ai_response)[0]
                message_id = int(match)
                SendMessage().delete_group_message(message_id=message_id)
                return ""

            def down_audio_handler(ai_response):
                video_id = re.findall(r"\$down_audio<([^>]+)>",ai_response)[0]
                if video_id[:2] == "BV":
                    def down_audio(video_id):
                        video_path = f"https://www.bilibili.com/video/{video_id}"
                        output_path = Bili_Video().download_audio(video_path)
                        SendMessage().send_group_message(user_id=config.ADMIN_ID, group_id=self.group_id, message=f"[CQ:record,file={output_path}]")
                    threading.Thread(target=down_audio, args=(video_id,)).start()
                elif video_id[:2] == "v=":
                    def down_audio(video_id):
                        video_url = f"https://www.youtube.com/watch?{video_id}"
                        output_path = YTB_video().download(video_url)
                        SendMessage().send_group_message(user_id=config.ADMIN_ID, group_id=self.group_id, message=f"[CQ:record,file={output_path}]")
                    threading.Thread(target=down_audio, args=(video_id,)).start()
                return ""

            def poke_handler(ai_response):
                qqid = re.findall(r"\$poke<([^>]+)>",ai_response)[0]
                if str(qqid) != str(config.ADMIN_ID):
                    SendMessage().send_group_poke(group_id=self.group_id, target_id=qqid)
                return ""

            def schedule_handler(match):
                # $schedule<datetime><task>
                pattern = re.compile(r"\$schedule<(?P<datetime>[^<>]+)><(?P<task>[^<>]+)>")
                m = pattern.search(ai_response)
                if m:
                    schedule_datetime = m.group("datetime")
                    schedule_task = m.group("task")
                    schedule_info = [schedule_datetime, self.group_id, schedule_task]
                    Schedule().add_schedule(schedule_info)
                return ""
            
            @config.temp_broswer_control_decorator
            def search_handler(ai_response):
                keyword = re.findall(r"\$search<([^>]+)>",ai_response)[0]
                result = Search().bing_search_tab(keyword=keyword)
                return "" if len(result) == 0 else f"\n关键词搜索结果是:{result}"
            
            @config.temp_broswer_control_decorator
            def searchimage_handler(ai_response):
                image_url = re.findall(r"\$searchimage<([^>]+)>",ai_response)[0]
                result = ImageSearch().google_search_image(image_url=image_url)
                return "" if len(result) == 0 else f"\n以图搜图结果是:{result}"

            def wiki_handler(ai_response):
                match=re.findall(r"\$wiki<([^>]+)>",ai_response)[0]
                wiki_result = Wiki().get_part(match)
                return str([wiki_result[0], wiki_result[1][:20]])

            def wikititle_handler(ai_response):
                match=re.findall(r"\$wikititle<([^>]+)>",ai_response)[0]
                wiki_title_result = Wiki().get_wiki_title(match)
                return str(wiki_title_result)

            def article_handler(ai_response):
                article_url = re.findall(r"\$article<([^>]+)>",ai_response)[0]
                article = ReadArticle().read(url=article_url)
                return "这是文章的结果:" + str(article)

            def bili_handler(ai_response):
                keyword = re.findall(r"\$bili<([^>]+)>",ai_response)[0]
                video_list = Bili_Video().get_titles(keyword=keyword)[:20]
                return "这是B站视频的搜索结果:" + str(video_list)+"之后如果要下载音频,请务必使用$down_audio<bv号>功能"
            
            @config.temp_broswer_control_decorator
            def ytb_handler(ai_response):
                keyword = re.findall(r"\$ytb<([^>]+)>",ai_response)[0]
                video_list = YTB_video().search(keyword=keyword)[:20]
                return "这是油管视频的搜索结果:" + str(video_list)+"之后如果要下载音频,请务必使用$down_audio<id号>功能"

            # -----------------------------------------
            # 功能表
            # -----------------------------------------
            handlers = {
                "$pixiv<": pixiv_handler,
                "$voice<": voice_handler,
                "$delete_msg<": delete_msg_handler,
                "$down_audio<": down_audio_handler,
                "$poke<": poke_handler,
                "$schedule<": schedule_handler,
                "$search<": search_handler,
                "$searchimage<": searchimage_handler,
                "$wiki<": wiki_handler,
                "$wikititle<": wikititle_handler,
                "$article<": article_handler,
                "$bili<": bili_handler,
                "$ytb<": ytb_handler,
            }

            for key,func in handlers.items():
                if key in ai_response:
                    result=func(ai_response)
                    result_text+=result

            # 清理并返回
            ai_response = ai_response.strip()
            
            if len(result_text)==0:
                pattern=r"\$[a-zA-Z0-9_]+<[^>]*>(<[^>]*>)*"
                ai_response=re.sub(pattern,"",ai_response).strip()
                pattern = r"\$[a-zA-Z_]+<[^>]*>"
                ai_response = re.sub(pattern, "", ai_response).strip()
                break
            
        return ai_response
