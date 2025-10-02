import csv
import os
import tools.config as config
from charset_normalizer import from_path

class HistoryMessage:
    def __init__(self):
        self.__message_csv_path=f"{config.CHATHISTORY_DIR}\\"

    def save_history_csv(self,message):
        """保存csv格式的历史消息"""
        try:
            nickname=message["sender"]["nickname"]
            group_id=message["group_id"]
            qq_id=message["user_id"]
            message_id=message["message_id"]
            raw_message=message["raw_message"].replace("amp;","")
            
            raw_message=raw_message[:100] if "[CQ:json" in raw_message else raw_message # 防止某些无用消息过长
            file_path=self.__message_csv_path+f"{group_id}.csv"
            csv_head=["User","qq_id","MessageID","Message"]

            if not os.path.isfile(file_path):
                with open(file_path,mode="w",encoding="utf-8") as f:
                    writer=csv.writer(f)
                    writer.writerow(csv_head)
            else:
                with open(file_path,mode="r",encoding="utf-8") as f:
                    reader=csv.reader(f)
                    header=next(reader,None)
                    if header!=csv_head:
                        with open(file_path,mode="w",encoding="utf-8") as f:
                            writer=csv.writer(f)
                            writer.writerow(csv_head)

            with open(file_path,mode="r",encoding="utf-8") as f:
                reader=csv.reader(f)
                lines=list(reader)
            if len(lines)>26:
                mess=[header]+lines[-25:]
                with open(file_path,mode="w",encoding="utf-8",newline="") as f:
                    writer=csv.writer(f)
                    writer.writerows(mess)

            with open(file_path,mode="a",newline="",encoding="utf-8")as f:
                writer=csv.writer(f)
                writer.writerow([nickname,qq_id,message_id,raw_message])
        except:
            pass
    
    def read_history_csv(self,group_id):
        """读取csv格式的历史消息"""
        file_path=self.__message_csv_path+f"{group_id}.csv"
        for i in range(3):
            try:
                with open(file_path,mode="r",encoding="utf-8") as f:
                    message=list(csv.reader(f))[:-1]
                    # print(message)
                    return message
            except:
                self.convert_to_utf8(file_path)
                
    def convert_to_utf8(self,input_path, output_path=None):
        # 尝试检测编码并读取内容
        result = from_path(input_path)
        best_guess = result.best()
        
        if best_guess is None:
            raise Exception("无法识别文件编码")

        original_encoding = best_guess.encoding
        content = str(best_guess)  # 或者 content = best_guess.decoded

        if output_path is None:
            output_path = input_path  # 原地覆盖

        # 写入 UTF-8 编码
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)

        config.print_normal_info(f"已将文件 {input_path} 从 {original_encoding} 转换为 UTF-8 编码。")