import csv
import os
from datetime import datetime
import tools.config as config
from tools.send_message import SendMessage
import glob
from PIL import Image, ImageDraw, ImageFont,ImageFilter
from charset_normalizer import from_path

class SpeechStatistics:
    def __init__(self):
        self.base_path = config.SPEEECH_STATISTICS
        self.date_file = os.path.join(self.base_path, "month_day.txt")
        self.font_path= config.FONT_PATH

    def can_handle(self, message):
        return "raw_message" in message

    def execute(self, message):
        raw_message = message["raw_message"]
        if raw_message == "今日逼话王":
            self.send_stats(message)
        else:
            self.save_stats(message)

    def _get_today(self):
        return f"{datetime.now().month}-{datetime.now().day}"
    
    def _delete_all_csv_in_folder(self,folder_path):
        # 构造匹配所有 csv 文件的通配符路径
        csv_files = glob.glob(os.path.join(folder_path, "*.csv"))
        
        for file_path in csv_files:
            try:
                os.remove(file_path)
                print(f"已删除: {file_path}")
            except Exception as e:
                print(f"删除失败: {file_path}, 错误: {e}")

    def _check_date(self):
        today = self._get_today()
        if not os.path.exists(self.date_file):
            with open(self.date_file, "w", encoding="utf-8") as f:
                f.write(today)
            return True

        with open(self.date_file, "r", encoding="utf-8") as f:
            stored_date = f.read().strip()

        if stored_date != today:
            with open(self.date_file, "w", encoding="utf-8") as f:
                f.write(today)
            self._delete_all_csv_in_folder(self.base_path)
            return True

        return False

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
    
    def save_stats(self, message):
        group_id = str(message["group_id"])
        nickname = message["sender"]["nickname"]
        user_id = str(message["sender"]["user_id"])
        file_path = os.path.join(self.base_path, f"{group_id}.csv")

        self._check_date()  # 重置时自动覆盖原始文件

        records = []
        updated = False
        
        for _ in range(3):
            try:
                if os.path.exists(file_path):
                    with open(file_path, "r", encoding="utf-8", newline="") as f:
                        reader = csv.reader(f)
                        records = list(reader)
                break
            except Exception as e:
                config.print_error_info(e,"speech_stats read error")
                self.convert_to_utf8(file_path)

        # 查找用户是否存在
        for row in records:
            if row[1] == user_id:
                row[2] = str(int(row[2]) + 1)
                updated = True
                break

        if not updated:
            records.append([nickname, user_id, "1"])

        with open(file_path, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerows(records)

    def send_stats(self, message):
        group_id = str(message["group_id"])
        file_path = os.path.join(self.base_path, f"{group_id}.csv")

        if not os.path.exists(file_path):
            return

        with open(file_path, "r", encoding="utf-8", newline="") as f:
            reader = csv.reader(f)
            data = [[row[0], row[1], int(row[2])] for row in reader]

        sorted_data = sorted(data, key=lambda x: x[2], reverse=True)

        if not sorted_data:
            return

        img_path = self.genImage(sorted_data, group_id)
        SendMessage().send_group_message(
            user_id=config.ADMIN_ID,
            group_id=group_id,
            message=f"[CQ:image,file={img_path}]"
        )
                

    def genImage(self, group_stats, group_id):
        # 图像尺寸与终端风格颜色
        width, height = 800, 640
        bg_color = (30, 20, 10)     # 深色背景
        text_color = (255, 160, 0)  # 橙色文本
        count_color = (255, 160, 0)  # 发言次数高亮
        cursor_color = (255, 200, 64)  # 光标颜色

        stats = sorted(group_stats, key=lambda x: x[2], reverse=True)

        # 创建画布
        img = Image.new("RGB", (width, height), bg_color)
        draw = ImageDraw.Draw(img)

        # 字体设置
        # try:
        font_small = ImageFont.truetype(self.font_path, 32)     # 昵称和UID
        font_large = ImageFont.truetype(self.font_path, 64)     # 发言次数
        # except:
        #     font_small = ImageFont.load_default()
        #     font_large = ImageFont.load_default()

        x_margin = 40
        y = 40
        line_spacing = 100

        # 绘制标题
        current_date = datetime.now()
        draw.text((x_margin, y), f"> {current_date.month}月{current_date.day}日 谁的话最多?", font=font_small, fill=text_color)
        y += 50
        draw.text((x_margin, y), "-" * 40, font=font_small, fill=text_color)
        y += 50

        # 绘制内容（两列）
        col1_x = x_margin
        col2_x = width // 2 + x_margin // 2
        col_y = y

        for i, (name, uid, count) in enumerate(stats):
            # if len(name) > 5:
            #     name = name[:5] + "..."

            col_x = col1_x if i % 2 == 0 else col2_x
            if i % 2 == 0 and i > 0:
                col_y += line_spacing

            # 昵称
            name=self.compute_name_length(name)
            name=f"[{i+1}] {name}"
            draw.text((col_x, col_y), name, font=font_small, fill=text_color)
            # UID
            uid=" "*6+f"{uid}"
            draw.text((col_x, col_y + 34), uid, font=font_small, fill=text_color)
            # 发言次数（大字体）
            draw.text((col_x +240, col_y+34), f"{count}次", font=font_small, fill=count_color)

        # 光标
        draw.text((x_margin, col_y + line_spacing + 10), "_", font=font_small, fill=cursor_color)

        # bloom
        bloom_img=self.apply_bloom(img)
        # 保存
        img_path = f"/groups/{group_id}.png"
        bloom_img.save(img_path)
        return img_path
    
    def apply_bloom(self,image, threshold=180, blur_radius=30, intensity=0.2):
        """
        给图像添加 Bloom 泛光效果。
        :param image: Pillow Image 对象
        :param threshold: 泛光亮度阈值（越低越容易泛光）
        :param blur_radius: 模糊半径
        :param intensity: 叠加强度 (0~1)
        :return: 叠加泛光后的新图像
        """
        # 将图像转换为 RGB 和灰度
        image = image.convert("RGB")
        gray = image.convert("L")

        # 生成掩码：灰度值超过 threshold 的部分会泛光
        mask = gray.point(lambda p: 255 if p > threshold else 0).convert("L")

        # 提取高亮区域（与原图做 AND 运算）
        glow = Image.new("RGB", image.size, (0, 0, 0))
        glow.paste(image, mask=mask)

        # 高斯模糊模拟溢光
        blurred = glow.filter(ImageFilter.GaussianBlur(blur_radius))

        # 混合模糊图层与原图（泛光强度）
        result = Image.blend(image, blurred, intensity)

        return result
    
    def compute_name_length(self,name):
        chars="0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
        length=0
        for c in name:
            if c in chars:
                length+=1
            else:
                length+=2
        if length>20:
            name=name[:8]+"..."
            
        return name
        