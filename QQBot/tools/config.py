from pathlib import Path
from datetime import datetime
import queue
import time
import json
import uuid
from filelock import FileLock
from threading import Thread
# from QQBot2.test.tui.tui_manager import add_message
from tools.rich_tui import add_msg

current_dir=Path(__file__).resolve().parent

def get_bot_dir(current_dir):
    Bot_dir=current_dir
    while Bot_dir.name != "QQBot" and Bot_dir.parent != Bot_dir:
        Bot_dir=Bot_dir.parent
    return Bot_dir
dir=get_bot_dir(current_dir)

# 路径
Aquestalk_PATH=dir/"apps/aquestalkplayer/AquesTalkPlayer.exe"
BLACK_LIST_PATH=dir/"data/blasklist.json"
GROUP_PATH=dir/"data/group.json"
PINYIN_TABLE=dir/"data/pinyin_table.json"
ROLES_PATH=dir/"data/roles.json"
PLUGINS_PATH=dir/"plugins"
GEMINI_PLUGINS_DIR=dir/"plugins/gemini_chat_plugins"
GEMINI_PLUGINS_JSON=dir/"plugins/gemini_chat_plugins/gemini_plugins.json"
TEMP_DIR=dir/"temp"
ERROR_DIR=dir/"data/error"

WAIFU_DIR=r"E:/Pictures/Camera Roll/waifu"

TEMP_BROSWER_QUEUE_JSON_PATH=dir/"temp/temp_broswer_queue.json"
TEMP_YUKKURI_DIR=r"E:/Music/yukkuri_voice"
TEMP_PHOTO_DIR=r"E:/Pictures/Camera Roll/waifu"
CHATHISTORY_DIR=dir/"dataChatHistory"

YUKKURI_VOICE_PATH="/voice.wav"
DOWN_AUDIO_PATH="/down_audio.mp3"
WEB_SEARCH_HTML=dir/"data/web_search.html"
SCHEDULE_PATH=dir/"data/schedule_task/schedule_task.json"

# 统计聊天发言记录的功能
# 存储文件夹
SPEEECH_STATISTICS=dir/"data/SpeechStats"
# 字体文件夹
FONT_PATH="test/ttf"

ADMIN_ID=0000

GEMINI_API_KEY=""
ZHIPU_API_KEY=""
HEADERS={
     "User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0"
}
COOKIES_PATH=dir/"data/cookies/cookies.json"
DEFAULT_PATH=dir/"data/default.json"
DEFAULT_ROLE_NAME=""

def DEFAULT_ROLE():
    path=dir/"data/default.json"
    with open(path,mode="r",encoding="utf-8")as f:
        data=json.load(f)
    return data["default_role"]


# 控制台输出信息
def print_func_info(start_message:str,end_message:str,info:str="FUNC"):
    """函数装饰器"""
    def decorator(func):
        def wrapper(*args,**kwargs):
            formatted_start_message=start_message.format(args=args,kwargs=kwargs)
            formatted_end_message=end_message.format(args=args,kwargs=kwargs)
            start_print_message=f"[{datetime.now().strftime('%H:%M')}]{formatted_start_message}"
            
            # print(start_print_message.strip())
            add_msg("func",start_print_message.strip())
            
            start=time.time()
            result=func(*args,**kwargs)
            result_content="" if result==None else f"..返回结果:{str(result).strip().replace("\n","")[:30]}"
            end=time.time()
            end_print_message=f"[{datetime.now().strftime('%H:%M')}][耗时:{end-start:.2f}s]{formatted_end_message}{result_content}.."
            # print(end_print_message.strip())
            add_msg("func",end_print_message.strip())
            return result
        return wrapper
    return decorator

@print_func_info(start_message="start:{kwargs}",end_message="end")
def gen_info(message:str):
    content=f"[{message}]"
    # print(content)
    add_msg("func",content)
    return True

def print_normal_info(info:str,func:str="FUNC"):
    """输出普通信息"""
    content=(f"[{datetime.now().strftime('%H:%M')}][{func}]{info}")
    add_msg("func",content)
    
def print_error_info(error:str,info:str,traceback_info:str=""):
    """输出报错信息"""
    now=datetime.now()
    year_month_day=now.strftime("%Y-%m_%d")
    hour_min_sec=now.strftime("%H:%M:%S")
    add_msg("error",f"[{hour_min_sec}]{info}..{error}")
    error_content=f"{hour_min_sec}{"-"*30}\n{info}..{error}\n{traceback_info}"
    error_path=year_month_day+" "+hour_min_sec+"|"+ERROR_DIR/f"{year_month_day}.txt"
    
    with open(error_path,mode="a+",encoding="utf-8")as f:
        f.write(error_content)
        
# 浏览器控制队列
class TempBroswerQueue:
    """浏览器操作队列相关"""
    def __init__(self):
        self.lock=FileLock(f"{dir}/temp/broswer_queue.json.lock")
    def add_queue(self,data):
        """添加新的队列"""
        with self.lock:
            try:
                queue_data=self.__read_json()
                queue_data.append(data)
                with open (TEMP_BROSWER_QUEUE_JSON_PATH,mode="w",encoding="utf-8") as f:
                    json.dump(queue_data,f,ensure_ascii=False,indent=4)
            except:
                with open(TEMP_BROSWER_QUEUE_JSON_PATH,mode="w",encoding="utf-8")as f:
                    f.write("[]")
    def delete_queue(self):
        """删除操作队列中的第一个元素"""
        with self.lock:
            queue_data=self.__read_json()
            if len(queue_data)>0:
                del queue_data[0]
            with open(TEMP_BROSWER_QUEUE_JSON_PATH,mode="w",encoding="utf-8")as f:
                json.dump(queue_data,f,ensure_ascii=False,indent=4)
    
    def gen_task_id(self)->str:
        """生成唯一标识符"""
        return uuid.uuid4().hex
    
    def compare_task_id(self,task_id)->bool:
        """比较队列中的第一个标识是否等于传入标识"""
        first_task_id=self.__read_json()[0]
        while True:
            if first_task_id==task_id:
                return True
            else:
                time.sleep(3)
                first_task_id=self.__read_json()[0]
    
    def __read_json(self):
        """读取json"""
        with self.lock:
            with open(TEMP_BROSWER_QUEUE_JSON_PATH,mode="r",encoding="utf-8")as f:
                return json.load(f)

def temp_broswer_control_decorator(func):
    """浏览器操纵队列的函数装饰器"""
    def wrapper(*args,**kwargs):
        temp_broswer_queue=TempBroswerQueue()
        task_id=temp_broswer_queue.gen_task_id()
        temp_broswer_queue.add_queue(task_id)
        if temp_broswer_queue.compare_task_id(task_id=task_id):
            result=func(*args,**kwargs)
        temp_broswer_queue.delete_queue()
        return result
    return wrapper


class TempFuncQueue:
    def __init__(self,temp_name):
        self.temp_path=f"{dir}/temp/{temp_name}.json"
        self.lock=FileLock(f"{dir}/temp/{temp_name}.json.lock")
    def gen_task_id(self):
        """生成标识符"""
        task_id=uuid.uuid4().hex
        data=self.read_json()
        data.append(task_id)
        with open(self.temp_path,mode="w",encoding="utf-8")as f:
            json.dump(data,f,ensure_ascii=False,indent=4)
        return task_id
    def compare_task(self,task_id):
        """检测是否进行"""
        temp_data=self.read_json()
        while True:
            if temp_data[0]==task_id:
                return True
            else:
                time.sleep(20)
    def read_json(self):
        """读取json"""
        try:
            with self.lock:
                try:
                    with open(self.temp_path,mode="r",encoding="utf-8")as f:
                        data=json.load(f)
                        return data
                except:
                    with open(self.temp_path,mode="w",encoding="utf-8")as f:
                        f.write("[]")
        except:
            with open(self.temp_path,mode="w",encoding="utf-8")as f:
                f.write("[]")
    def delete_queue(self):
        """删除标识"""
        data=self.read_json()
        if len(data)>0:
            del data[0]
        with open(self.temp_path,mode="w",encoding="utf-8")as f:
            json.dump(data,f,ensure_ascii=False,indent=4)

def temp_func_queue(name):
    """创建任意函数的使用队列,函数装饰器"""
    def decorator(func):
        def wrapper(*args,**kwargs):
            TFQ=TempFuncQueue(name)
            task_id=TFQ.gen_task_id()
            if TFQ.compare_task(task_id):
                result=func(*args,**kwargs)
            TFQ.delete_queue()
            return result
        return wrapper
    return decorator

# cookie tools
def write_cookie(raw_cookie_path,target_path,cookie_name):
    """从原始cookie写入新的cookie"""
    raw_cookie_path=r"\test\raw_cookie.txt"
    with open(raw_cookie_path,mode="r",encoding="utf-8")as f:
        raw_data=f.read().replace(" ","").strip()
    raw_list=raw_data.split(";")
    cookie_dic={}
    for i in raw_list:
        ele=i.split("=")
        cookie_dic[f"{ele[0]}"]=ele[1]
    with open(target_path,mode="r",encoding="utf-8")as f:
        cookie_data=json.load(f)
    while True:
        if cookie_name in cookie_data:
            break
        else:
            cookie_data[cookie_name]={}
    cookie_data[cookie_name]=cookie_dic
    with open(target_path,mode="w",encoding="utf-8")as f:
        json.dump(cookie_data,f,ensure_ascii=False,indent=4)
def write_cookie_drissionpage(raw_cookie_path,target_path,cookie_name,domain):
    """从原始cookie写入新的cookie,DrissionPage要求"""
    with open(raw_cookie_path,mode="r",encoding="utf-8")as f:
        raw_data=f.read().replace(" ","").strip()
    raw_list=raw_data.split(";")
    cookie_dic={}
    for i in raw_list:
        ele=i.split("=")
        cookie_dic[f"{ele[0]}"]=ele[1]
    cookie_dic["path"]="/"
    cookie_dic["domain"]=domain
    with open(target_path,mode="r",encoding="utf-8")as f:
        cookie_data=json.load(f)
    while True:
        if cookie_name in cookie_data:
            break
        else:
            cookie_data[cookie_name]={}
    cookie_data[cookie_name]=cookie_dic
    with open(target_path,mode="w",encoding="utf-8")as f:
        json.dump(cookie_data,f,ensure_ascii=False,indent=4)
        
if __name__=="__main__":
    pass