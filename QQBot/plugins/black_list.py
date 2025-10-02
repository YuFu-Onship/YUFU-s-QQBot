import re
import tools.config as config
import json

class BlackList:
    def __init__(self):
        self.black_list_path=config.BLACK_LIST_PATH

    def can_handle(self,message)->bool:
        if "raw_message" in message:
            raw_message=message["raw_message"]
            if "/黑名单" in raw_message and "[CQ:at,qq=" in raw_message and message["user_id"]==config.ADMIN_ID:
                return True
            elif "/白名单" in raw_message and "[CQ:at,qq=" in raw_message and message["user_id"]==config.ADMIN_ID:
                return True
            
    def execute(self,message):
        self.message=message
        self.raw_message=message["raw_message"]
        qq_ids=re.findall(r"\[CQ:at,qq=(\d+)\]",self.raw_message)
        for qq_id in qq_ids:
            black_list=self.__load_black_list()
            self.__add_black_list(black_list=black_list,qq_id=int(qq_id))
            self.__save_black_list(black_list=black_list)

    def __load_black_list(self):
        """加载黑名单"""
        try:
            with open(self.black_list_path,mode="r",encoding="utf-8") as f:
                blacklist=json.load(f)
                return blacklist
        except:
            config.print_normal_info(info="创建新的黑名单内容",func="BALCKLIST")
            with open(self.black_list_path,mode="w",encoding="utf-8") as f:
                f.write("[]")

    def __save_black_list(self,black_list)->None:
        """保存黑名单"""
        config.print_normal_info(info="保存黑名单",func="BALCKLIST")
        with open(self.black_list_path,mode="w",encoding="utf-8") as f:
            json.dump(black_list,f,ensure_ascii=False,indent=4)
    
    def __add_black_list(self,black_list,qq_id)->None:
        """添加/移除用户黑名单"""
        if "/黑名单" in self.raw_message:
            if qq_id in black_list:
                config.print_normal_info(info="用户已在黑名单",func="BALCKLIST")
            else:
                config.print_normal_info(info="添加用户进入黑名单",func="BALCKLIST")
                black_list.append(qq_id)
        elif "/白名单" in self.raw_message:
            if qq_id in black_list:
                config.print_normal_info(info="将用户移除黑名单",func="BALCKLIST")
                black_list.remove(qq_id)
        else:
            pass