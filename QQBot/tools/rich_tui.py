import asyncio
import os
import threading
from rich.console import Console,Group
from rich.progress import Progress
from rich.panel import Panel
from rich.live import Live
from rich.layout import Layout
from rich.text import Text
from datetime import datetime
from threading import Thread
import time


console=Console()
tui=None


class ProgressBar:
    def __init__(self,name,total):
        self.progress=Progress()
        
        self.name=name
        self.task=self.progress.add_task("",total=total)
        
        self.is_update=False
        self.is_finish=False
    
    def progress_update(self):
        self.progress.update(self.task,advance=1)
    
    @property
    def finished(self):
        return self.progress.finished

    def render(self):
        return Group(
            f"{self.name}",
            self.progress
        )

class BotUI:
    def __init__(self):
        self.msg_chat=[]
        self.msg_func=[]
        self.msg_error=[]
        self.last_rows,self.last_cols=console.size
        
        self.temp_time=0
        
    def make_layout(self):           
        layout=Layout()
        layout.split(
            Layout(name="status",size=3),#高度
            Layout(name="middle",ratio=3),
            Layout(name="error",size=6),
        )
        layout["middle"].split_row(
            Layout(name="chat",ratio=3),
            Layout(name="func",ratio=1)
        )
        return layout
    
    def update_layout(self,layout:Layout,dt,live=None):
        # update msg
        self.msg_chat=self.msg_chat[-80:]
        self.msg_error=self.msg_error[-20:]
        self.msg_func=self.msg_func[-20:]
        rows, cols = console.size
        
        #update func and error
        self.temp_time+=dt
        if self.temp_time>=180:
            os.system("cls")
            self.temp_time=0
        #     if len(self.msg_func)!=0:
        #         del self.msg_func[0]
        #     if len(self.msg_error)!=0:
        #         del self.msg_error[0]
        #     self.temp_time=0
        
        
        # update layout
        now=datetime.now().strftime("%Y年%m月%d日 %H:%M:%S")
        layout["status"].update(Panel(
            f"时间:{now}\t大小:{rows}x{cols}",
            title="[bold]Status[/bold]",
            title_align="left",
            border_style="white"
        ))
        
        new_msg_chat=self.truncate_messages(self.msg_chat,int(rows*0.75)-4)
        new_msg_func=self.truncate_messages(self.msg_func,int(rows*0.25)-4)
        new_msg_error=self.truncate_messages(self.msg_error,int(rows)-4)
        
        max_chat_lines=cols-11
        layout["chat"].update(Panel(
            f"[green]{"\n".join(new_msg_chat[-max_chat_lines:])}[green]",
            title="[bold]Body[/bold]",
            title_align="left",
            border_style="green"
        ))
        layout["func"].update(Panel(
            f"[cyan]{"\n".join(new_msg_func[-max_chat_lines:])}[cyan]",
            title=f"[bold]Func[/bold]",
            title_align="left",
            border_style="cyan"
        ))
        layout["error"].update(Panel(
            f"[orange1]{"\n".join(new_msg_error[-4:])}[orange1]",
            title=f"[bold]Error[/bold]",
            title_align="left",
            border_style="orange1"
        ))
        
        # update resize
        if self.last_cols!=cols or self.last_rows!=rows:
            os.system("cls")
            # console.clear()
            if live:
                live.refresh()
        self.last_rows=rows
        self.last_cols=cols
        return layout
    
    def add_func_message(self,name,total):
        pass
    def add_message(self,type_:str,content:str):
        if type_ == "chat":
            self.msg_chat.append(content)
        elif type_ == "func":
            self.msg_func.append(content)
        elif type_ == "error":
            self.msg_error.append(content)

    def main(self):
        layout=self.make_layout()
        dt=1
        with Live(self.update_layout(layout,dt),refresh_per_second=1,console=console)as live:
            while True:
                time.sleep(dt)
                live.update(self.update_layout(layout,dt,live))
                live.refresh()
    
    def truncate_messages(self,messages: list[str], max_length: int) -> list[str]:
        """
        按照中英文宽度截断消息列表。

        参数:
            messages (list[str]): 原始消息列表
            max_length (int): 最大允许长度 (ASCII=1, 非ASCII=2)

        返回:
            list[str]: 截断后的消息列表
        """
        chars = """
        0123456789
        abcdefghijklmnopqrstuvwxyz
        ABCDEFGHIJKLMNOPQRSTUVWXYZ
        []-=_+|;':<>,./?!@#$%^&*()
        """
        truncated = []

        for msg in messages:
            length = 0
            new_message = ""
            for c in msg:
                length += 1 if c in chars else 2
                if length > max_length:
                    break
                new_message += c
            truncated.append(new_message)

        return truncated
    
class ProgressBar:
    """创建一个进度条,输入名称和总数"""
    def __init__(self,name,total=None):
        self.progress=Progress()
        
        self.name=f"[cyan]{name}[/cyan]"
        self.base_name=name
        self.task=self.progress.add_task("",total=total)
        self.is_finish=False
        self.start_time=time.time()
    
    def set_total(self,total):
        """当函数为动态循环时,使用这个"""
        self.progress.update(self.task,total=total)
        
    def update(self,step=1):
        """更新进度条"""
        running_time=time.time()-self.start_time
        self.name=f"[cyan]{self.base_name}[cyan][white][{running_time:.1f}s][white]"
        self.progress.update(self.task,advance=step)
    
    @property
    def finished(self):
        """程序完成"""
        return self.progress.finished

    def render(self):
        """构建需要显示的信息"""
        return Group(
            f"{self.name}",
            self.progress
        )

def add_func2task(name,total=None):
    """将任务添加到函数列表"""
    def decorator(func):
        def wrapper(*args,**kwargs):
            bar=ProgressBar(name,total)
            # tasks.append(bar)
            if total is None:
                return func(bar,*args,**kwargs)
            elif total==1:
                result=func(*args,**kwargs)
                bar.update(1)
                return result
            return func(bar,*args,**kwargs)
        return wrapper
    return decorator

def receive_message(ui:BotUI):
    i=0
    while True:
        ui.add_message("chat",f"message...{i}")
        i+=1
        time.sleep(0.1)

def add_msg(type_:str,content:str):
    global tui
    if tui:
        tui.add_message(type_,content)

def start_tui(func):
    def __runner():
        global tui
        tui=BotUI()
        t=threading.Thread(
            target=lambda:asyncio.run(func(tui)),
            daemon=True
        )
        
        t.start()
        tui.main()
    
    # threading.Thread(target=__runner,daemon=True).start()
    __runner()

if __name__=="__main__":
    # main()
    pass