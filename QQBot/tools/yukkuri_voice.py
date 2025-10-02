import json
import subprocess
import pypinyin
import re
import string
import tools.config as config
# import config


class Aquestalk:
    """使用auqestalk生成油库里语言"""
    def __init__(self):
        self.aqusetalk_path=config.Aquestalk_PATH
        self.output_path=config.YUKKURI_VOICE_PATH
        # self.pinyin_table=config.PINYIN_TABLE

    def talk(self,content:str):
        """直接在控制台中输出音频"""
        command=[self.aqusetalk_path,"/T",f"{content}"]
        subprocess.run(command,check=True,text=True,capture_output=True)
    def save_sound(self,content:str):
        """保存为输出目标位置"""
        command=[self.aqusetalk_path,"/T",f"{CharToKata().gen_kata(content)}","/W",self.output_path]
        subprocess.run(command,check=True,text=True,capture_output=True)
        return self.output_path

class CharToKata:
    """处理字符->日语片假音"""
    def __init__(self):
        pinyin_table=config.PINYIN_TABLE
        with open(pinyin_table,mode='r',encoding="utf-8") as f:
            self.pinyin_dict=json.load(f)

    def gen_kata(self,text:str):
        cont=""
        chinese_punctuation = "，。！？、；：“”‘’（）《》【】—…"
        for char in text:
            if re.match(r'[\u4e00-\u9fa5]', char) is not None:
                pinyin_char=pypinyin.lazy_pinyin(char)[0]
                if pinyin_char in self.pinyin_dict:
                    kata_char=self.pinyin_dict[pinyin_char]
                else:
                    kata_char=""
                cont+=kata_char
            elif char in string.punctuation or char in chinese_punctuation:
                cont += char
            else:
                cont+=char
        return cont

if __name__=="__main__":
    test=CharToKata()
    message="哎呀"
    text=test.gen_kata(message)
    print(text)
    voice=Aquestalk()
    voice.talk(text)