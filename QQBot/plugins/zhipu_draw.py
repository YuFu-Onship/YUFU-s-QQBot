import tools.config as config
from tools.send_message import SendMessage
from zhipuai import ZhipuAI
import requests
class Draw:
    def __init__(self):
        pass
    def can_handle(self,message):
        if "raw_message" in message:
            if "#draw" in message["raw_message"]:
                return True
    def execute(self,message):
        self.message=message
        self.raw_message=self.message["raw_message"]
        self.group_id=self.message["group_id"]
        self.client=ZhipuAI(api_key=config.ZHIPU_API_KEY)
        self.prompt=self.raw_message
        self.__draw(prompt=self.prompt)
    
    @config.print_func_info(start_message="开始画画",end_message="绘画完毕,消息已发送")
    def __draw(self,prompt):
        response = self.client.images.generations(
            model ="cogview-4-250304",#填写需要调用的模型名称
            prompt=prompt)
        image_url=response.data[0].url
        image_path=f"{config.TEMP_PHOTO_DIR}\\zhipu_image.png"
        response=requests.get(url=image_url).content
        with open(image_path,mode="wb") as f:
            f.write(response)
        content=f"[CQ:image,file={image_path}]"
        SendMessage().send_group_message(user_id=config.ADMIN_ID,group_id=self.group_id,message=content)