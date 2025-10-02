import traceback
import pygetwindow as gw
import time
import pyautogui

class Window_Info:
    def __init__(self):
        pass
    def window_location(self,name:str="Chrome")->list:
        """置顶窗口并返回左上角坐标"""
        wins=[w for w in gw.getAllTitles()]
        # print(wins)
        for title in wins:
            if name in title:
                name=title
        # print(name)
        windows=[w for w in gw.getWindowsWithTitle(name) if w.visible]
        # print(windows)
        # 置顶显示窗口
        if windows:
            win=windows[0]
            win.minimize()
            time.sleep(1)
            win.restore()
            try:
                win.activate()
            except:
                print(traceback.print_exc())

        # 获得坐标
        left,top=win.left,win.top
        return [left,top]
    def click_location(self,location:list)->None:
        """点击屏幕某一位置"""
        pyautogui.moveTo(location[0],location[1],duration=0.1)
        pyautogui.click()
        
if __name__=="__main__":
    test=Window_Info()
    test.window_location("QQ")