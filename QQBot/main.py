import os
from pydoc import text
import queue
import importlib.util
import re
import time
import tools.config as config
import websockets
import json
import threading
import asyncio
import traceback
from tools.history_message import HistoryMessage
from tools.schedule import Schedule
from datetime import datetime
# from tools.tui import BotUI
# from tools.tui_manager import start_tui,add_message
from tools.rich_tui import start_tui,add_msg


message_queue=asyncio.Queue()
BIDI_CONTROL = re.compile(r'[\u202A-\u202E\u2066-\u2069]')
VS16_CONTROL = re.compile(r'\uFE0F')
ZWJ_CONTROL  = re.compile(r"\u200D")
MODI_CONTROL = re.compile(r'[\U0001F3FB-\U0001F3FF]')

class PluginManager:
    """动态加载插件"""
    def __init__(self,plugin_dir="plugins"):
        self.plugin_dir=plugin_dir
        self.plugins=[]

    def _load_plugins(self)->list:
        """扫描插件并将实例化后的插件类输出为列表"""
        for file_name in os.listdir(self.plugin_dir):
            if file_name.endswith(".py"):
                module_name=file_name[:-3]
                module_path=os.path.join(self.plugin_dir,file_name)
                # output_text(f"loadind {module_name}\n")
                # print(f"loadind {module_name}")
                add_msg("func",f"{module_name}")
                # 动态加载模块
                spec=importlib.util.spec_from_file_location(name=module_name,location=module_path)    # 创建模块说明,说明模块路径
                module=importlib.util.module_from_spec(spec=spec)   # 创建模块对象
                spec.loader.exec_module(module=module)  # 执行模块代码
                # 遍历模块中的类
                for attr_name in dir(module):
                    attr=getattr(module,attr_name)
                    # 确保attr是一个类 | 检测类是否定义了can_handle | 检测类是否定义了execute | 尝试实例化类
                    if isinstance(attr,type) and hasattr(attr,"can_handle") and hasattr(attr,"execute") and attr():
                        self.plugins.append(attr)
        return self.plugins

def load_gemini_plugins():
    """在json文件中写入gemini_chat插件"""
    gemini_plugins_dir=config.GEMINI_PLUGINS_DIR
    gemini_plugins_json=config.GEMINI_PLUGINS_JSON
    plugin_map={}
    for file_name in os.listdir(gemini_plugins_dir):
        if not file_name.endswith(".py"):
            continue

        module_name=file_name[:-3]
        module_path=os.path.join(gemini_plugins_dir,file_name)
        print(f"loading {module_name}")

        spec=importlib.util.spec_from_file_location(name=module_name,location=module_path)
        module=importlib.util.module_from_spec(spec=spec)
        spec.loader.exec_module(module=module)

        for attr_name in dir(module):
            attr=getattr(module,attr_name)
            if isinstance(attr,type) and hasattr(attr,"keyword") and hasattr(attr,"execute") and attr():
                keyword=attr().keyword()
                plugin_map[keyword]=attr.__name__
    with open(gemini_plugins_json,mode="w",encoding="utf-8")as f:
        json.dump(plugin_map,f,ensure_ascii=False,indent=4)

    print(f">共加载了{len(plugin_map)}个ai_response插件!")


async def receive_message(plugins)->None:
    '''接受消息'''
    uri = "ws://localhost:3001"
    headers = config.HEADERS

    # 定时器任务
    async def schedule_task():
        while True:
            await asyncio.sleep(55)  # 每分钟一次
            current_time=datetime.now().strftime("%Y-%m-%d %H:%M")
            # config.print_normal_info("定时器刷新了一次")
            Schedule().main(current_time)

    async with websockets.connect(uri, extra_headers=headers) as websocket:
        # 并行跑定时器
        asyncio.create_task(schedule_task())
        # 正常收消息
        while True:
            message = json.loads(await websocket.recv())
            # tui.add_message("chat",str(message))
            threading.Thread(target=execute_message, args=(plugins, message,)).start()


def execute_message(plugins,message)->None:
    """使用插件系统处理消息"""
    # while True:
    #     message=await message_queue.get()
    if check_group_true(message):
        HistoryMessage().save_history_csv(message=message)
        if check_black_list(message=message) or message["user_id"]==config.ADMIN_ID:
            show_message(message=message)
            try:
                def run_plugin(message):
                    for plugin_cls in plugins:
                        plugin=plugin_cls() # 新建示例,避免插件共享self
                        if plugin.can_handle(message):
                            plugin.execute(message)
                run_plugin(message=message)
            except Exception as e:
                config.print_error_info(error=e,info="插件运行出错",traceback_info=traceback.print_exc())

def output_text(text:str,wait:float=0.01)->None:
    """逐字逐字地输出信息,虚荣心..."""
    for char in text:
        print(char,end="")
        time.sleep(wait)
    # print("\n")

def check_group_true(message)->bool:
    """检测群组消息"""
    if "group_id" in message:
        group_id=message["group_id"]
        with open (config.GROUP_PATH,mode="r",encoding="utf-8") as f:
            groups=json.load(f)
        for group in groups:
            for id in group.values():
                if str(group_id)==id and group["pass"]==True:

                    # print(message)

                    return True

def check_black_list(message)->bool:
    """检测用户是否在黑名单"""
    try:
        with open(config.BLACK_LIST_PATH,mode="r",encoding="utf-8") as f:
            blacklist=json.load(f)
        if message["user_id"] in blacklist:
            return False
        else:
            return True
    except:
        with open(config.BLACK_LIST_PATH,mode="w",encoding="utf-@19918") as f:
            f.write("[]")
        return True


def show_message(message)->None:
    """处理消息,在终端展示"""
    # print(message)
    current_time=datetime.now().strftime("%m-%d %H:%M:%S")
    content=f"[{datetime.now().strftime('%H:%M')}]群聊({message["group_id"]})->"
    if "sub_type" in message:
        if message["sub_type"]=="normal":
            raw_message=message["raw_message"].replace("\n","").replace(" ","")
            if "sender" in message:
                sender=f"{message["sender"]["nickname"]}({message["sender"]["user_id"]}):"
                content+=sender
            if "[CQ:" in raw_message:
                raw_message=re.sub(r"(\[CQ:\w+),[^\]]+\]", r"\1]", raw_message)
            content+=raw_message[:70]+"..." if len(raw_message)>=70 else raw_message
        elif message["sub_type"]=="poke":
                content+=f"{message["user_id"]}戳了戳{message["target_id"]}"
    else:
        if message["notice_type"]=="group_recall":
            content+=f"{message["operator_id"]}撤回了一条消息"
    
    content=BIDI_CONTROL.sub("",content)
    content=VS16_CONTROL.sub("",content)
    content=ZWJ_CONTROL.sub("",content)
    content=MODI_CONTROL.sub("",content)
    # print(content)
    add_msg("chat",content)

def clear_temp():
    for filename in os.listdir(config.TEMP_DIR):
        if filename.endswith(".json"):
            full_name=os.path.join(config.TEMP_DIR,filename)
            try:
                with open(full_name,mode="w",encoding="utf-8")as f:
                    f.write("[]")
            except:
                pass

async def main(tui_instance): # 接受 tui 实例作为参数
    """主程序运行的地方"""
    global tui
    tui = tui_instance
    clear_temp()
    plugins=PluginManager(plugin_dir=config.PLUGINS_PATH)._load_plugins()
    add_msg("func",f"[Plugins]共加载了{len(plugins)}个插件")
    await receive_message(plugins=plugins)


if __name__=="__main__":
    start_tui(main)
    while True:
        pass