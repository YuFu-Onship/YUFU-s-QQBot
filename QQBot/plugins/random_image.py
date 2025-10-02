import requests
import random
import tools.config as config
from tools.send_message import SendMessage

class RandomImage:
    def __init__(self):
        pass
    def can_handle(self,message):
        if "raw_message" in message:
            raw_message=message["raw_message"]
            if "来点东方"==raw_message or "#waifu"==raw_message:
                return True
            
    def execute(self,message):
        self.message=message
        self.raw_message=self.message["raw_message"]
        self.group_id=self.message["group_id"]
        if "来点东方"==self.raw_message:
            content=f"[CQ:image,file={self.__touhou_image()}]"
        elif "#waifu"==self.raw_message:
            waifu_path=random.choice([self.__pc_image(),self.__pe_image()])
            content=f"[CQ:image,file={waifu_path}]"
        SendMessage().send_group_message(user_id=config.ADMIN_ID,group_id=self.group_id,message=content)

    def __pe_image(self):
        """随机适用于手机显示的图片"""
        pe_num=random.randint(1,3069)
        pe_url=f"https://img.loliapi.cn/i/pe/img{pe_num}.webp"
        response=requests.get(url=pe_url).content
        image_path=f"{config.TEMP_PHOTO_DIR}\\waifu_pe.jpg"
        with open(image_path,mode="wb") as f:
            f.write(response)
        return image_path

    def __pc_image(self):
        """随机适用于横屏显示的图片"""
        pc_num=random.randint(1,696)
        pc_url=f"https://img.loliapi.cn/i/pe/img{pc_num}.webp"
        response=requests.get(url=pc_url).content
        image_path=f"{config.TEMP_PHOTO_DIR}\\waifu_pc.jpg"
        with open(image_path,mode="wb") as f:
            f.write(response)
        return image_path
    def __touhou_image(self):
        """随机东方图片"""
        url="https://img.paulzzh.com/touhou/random"
        response=requests.get(url=url).content
        image_path=f"{config.TEMP_PHOTO_DIR}\\touhou_image.jpg"
        with open(image_path,mode="wb") as f:
            f.write(response)
        return image_path