# YUFU-s-QQBot
这是一个由python写的适用于napcat NTQQ的QQ机器人代码


# 使用指南
1. 首先在tools.config中填写相关的信息, 包括api_key, qqid以及一些路径文件

2. 源码包中不包含Aquestalk软件本体, 需要自己去下载,这是网址:https://www.a-quest.com/products/aquestalk10.html

3. napcat 网络配置中需启用 http服务器 与 websocket服务器 , 设置保持默认即可

# 相关命令

来点东方 :发送随机的一张东方图

今日逼话王 :发送该群组内的发言数量前十名

#pcomic 漫画pv号 :自动打开浏览器并下载该pv号下的漫画图片

#parts 作品pv号 :自动打开浏览器下载该pv号下的作品, 注意:仅仅适用于含有多张图片的作品页

#puser 作者pv号 20 :自动打开浏览器随机下载该作者的20张作品

#role :可以调用对应角色的ai

#壁纸3张Touhou :从wallhaven上下载3张touhu图片

# 注意事项

1. 大部分的功能都是与ai聊天挂钩, 例如从pixiv上获取特定tag的图片, 从bilibili上下载音频, 油库里语音, 以及众多其他功能, 具体详见 plugins/gemini_chat_options文件夹中的txt. 

2. 我的代码写得比较乱以及有些功能属于废弃状态, 可能初次部署会比较困难

# 其他

比起QQBot, 这其实更像一个爬虫组合包. 
