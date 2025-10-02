import time
import traceback
import requests
from DrissionPage import ChromiumPage
from bs4 import BeautifulSoup
from lxml import etree
import re
import tools.config as config

class Search:
    """从搜索引擎搜索关键词并返回结果"""
    def __init__(self):
        pass
        # print(f"检索的关键词是:{self.keyword}")
    def bing_search(self)->str:
        try:
            html_path=config.WEB_SEARCH_HTML
            url=f"https://www.cn.bing.com/search?q={self.keyword}&mkt=zh-CN"
            print(f"url:{url}")
            headers={
                "user-agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0",
                "accept-language":"zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6"
            }
            response=requests.get(url=url,headers=headers)

            result_source=response.text

            with open(html_path,mode="w",encoding="utf-8") as f:
                f.write(response.text)
            with open(html_path,mode="r",encoding="utf-8") as f:
                result_source=f.read()

            soup=BeautifulSoup(result_source,"html.parser")
            info_b_result=soup.find("ol",id="b_results")
            info_b_algo=info_b_result.findAll("li",class_="b_algo")
            result=[]
            for i in info_b_algo:
                info_target=i.find("a",target="_blank")
                # info_href=i.find("a",target="_blank")["href"]
                info_caption=i.find("div",class_="b_caption")
                dic={
                    "name":info_target.text,
                    "cont":info_caption.text
                }
                result.append(dic)
            return str(result)
        except Exception as e:
            return f"internet_error:{e}"
    
    @config.print_func_info(start_message="开始搜索<{kwargs}>",end_message="搜索完毕")
    def bing_search_tab(self,keyword)->list:
        url=f"https://www.cn.bing.com/search?q={keyword}&mkt=zh-CN"
        tab=ChromiumPage().latest_tab
        tab.get(url)
        time.sleep(1)
        html_source=tab.html
        soup=BeautifulSoup(html_source,"html.parser")
        info_b_result=soup.find("ol",id="b_results")
        info_b_algo=info_b_result.findAll("li",class_="b_algo")
        result=[]
        for i in info_b_algo:
            info_target=i.find("a",target="_blank")
            info_href=i.find("a",target="_blank")["href"]
            info_caption=i.find("div",class_="b_caption")
            dic={
                "name":info_target.text,
                "cont":info_caption.text
            }
            result.append(dic)
        tab.close()
        return result

class ImageSearch:
    
    def __init__(self):
        pass
    
    @config.print_func_info(start_message="开始使用google搜图",end_message="搜图完毕")
    def google_search_image(self,image_url):
        try:
            tab=ChromiumPage().latest_tab
            google_url="https://www.google.com/webhp"
            tab.get(google_url)
            
            image_search_buttom="xpath=/html/body/div[1]/div[3]/form/div[1]/div[1]/div[1]/div[1]/div[3]/div[3]"
            image_url_input_buttom="xpath=/html/body/div[1]/div[3]/form/div[1]/div[1]/div[1]/div[2]/c-wiz/div[2]/div/div[2]/div[2]/div[2]/div[2]/input"
            # image_url_input_buttom='xpath://button[text()="请粘贴图片的链接"]'
            search_buttom="xpath=/html/body/div[1]/div[3]/form/div[1]/div[1]/div[1]/div[2]/c-wiz/div[2]/div/div[2]/div[2]/div[2]/div[2]/div"
            
            appear_match_buttom="xpath=/html/body/div[3]/div/div[3]/div/div[1]/div/div/div[1]/div[5]"
            extra_match_buttom="xpath=/html/body/div[3]/div/div[3]/div/div[1]/div/div/div[1]/div[2]"            
            
            try:
                start_page_source=tab.html
                start_page_soup=BeautifulSoup(start_page_source,"html.parser")
                image_search_element=start_page_soup.find(attrs={"aria-label":"按图搜索"})
                image_search_buttom="xpath=/html/"+self.get_bs4_xpath(image_search_element)
            except Exception as e:
                print(e)
                print(traceback.print_exc())
            
            tab.ele(image_search_buttom).click()
            start_page_source=tab.html
            start_page_soup=BeautifulSoup(start_page_source,"html.parser")
            image_url_input_element=start_page_soup.find(attrs={"placeholder":"请粘贴图片的链接"})
            image_url_input_buttom="xpath=/html"+self.get_bs4_xpath(image_url_input_element)
            tab.ele(image_url_input_buttom).input(image_url)
            
            block_element=image_url_input_element.parent
            search_element=[child for child in block_element.children if getattr(child,"name",None)][1]
            search_buttom="xpath=/html"+self.get_bs4_xpath(search_element)
            tab.ele(search_buttom).click()
            
            time.sleep(1)

            error_ele_info="xpath=//html/body/c-wiz/div/div[2]/div/div/div[2]/div[2]"
            
            if tab.ele(error_ele_info):
                # text= tab.ele(error_ele_info).text
                tab.close()
                # if "如要查找图片的网址，请右键点击并选择“复制图片地址”，然后重试。如果仍然无法访问，可能是网址拼写错误或者图片未公开发布。" in text:
                return ["None","Error:可能是网址错误"]
            

            # 获得模糊匹配与完全匹配的按钮的元素
            show_page_source=tab.html
            show_page_soup=BeautifulSoup(show_page_source,"html.parser")
            info_listitems=show_page_soup.find_all("div",role="listitem")
            for info_listitem in info_listitems:
                if "完全匹配的结果" in info_listitem.text.strip():
                    extra_match_buttom="xpath=/html"+self.get_bs4_xpath(info_listitem)
                elif "外观匹配" in info_listitem.text.strip():
                    appear_match_buttom="xpath=/html"+self.get_bs4_xpath(info_listitem)

            # print(extra_match_buttom)
            # print(appear_match_buttom)
            
            # 获得模糊匹配的结果
            while True:
                if not tab.ele(appear_match_buttom):
                    time.sleep(2)
                else:
                    time.sleep(3)
                    tab.ele(appear_match_buttom).click()
                    time.sleep(2)
                    break
            appearance_source=tab.html

            # 获得完全匹配的结果
            while True:
                if not tab.ele(extra_match_buttom):
                    time.sleep(2)
                else:
                    tab.ele(extra_match_buttom).click()
                    time.sleep(3)
                    break
            absolute_source=tab.html
        except:
            tab.close()
            return ["没有模糊匹配的结果","没有完全匹配的结果,请不要使用这个功能继续查找了"]

        try:
            appearance_list=[]
            html=etree.HTML(appearance_source)
            appearance_info=html.xpath('//*[@id="rso"]/div/div/div/div/div[1]/div/div')[0].xpath('./div')
            
            for i in appearance_info[:20]:
                html_code=etree.tostring(i,encoding="utf-8").decode("utf-8")
                info=BeautifulSoup(html_code,"html.parser").text.strip().replace(" ","").replace("\n"," ")
                info=re.sub(r"\s+","|",info)
                appearance_list.append(info)
            
            absolute_list=[]
            abs_html=etree.HTML(absolute_source)
        except:
            tab.close()
            return ["没有模糊匹配的结果","没有完全匹配的结果,请不要使用这个功能继续查找了"]
        
        try:
            absolute_info=abs_html.xpath('//*[@id="rso"]')[0].xpath("./div")
            for i in absolute_info[:20]:
                html_code=etree.tostring(i,encoding="utf-8").decode("utf-8")
                info=BeautifulSoup(html_code,"html.parser").text.strip().replace(" ","").replace("\n"," ")
                info=re.sub(r"\s+","|",info)
                absolute_list.append(info)
        except:
            pass
        tab.close()
        
        final_result=f"外观匹配结果:{str(appearance_list)};========;完全匹配结果:{str(absolute_list)}"
        return final_result
    
    def get_bs4_xpath(self,element):
        """通过bs4获得目标xpath路径"""
        path = []
        while element.name!="html":
            siblings = [sib for sib in element.parent.find_all(element.name,recursive=False)]
            if len(siblings) == 1:
                path.append(f"{element.name}")
            else:
                index = siblings.index(element) + 1
                path.append(f"{element.name}[{index}]")
            element = element.parent
        return '/' + '/'.join(reversed(path))


if __name__=="__main__":
    url=""
    test=ImageSearch()
    test.google_search_image(url)
    pass