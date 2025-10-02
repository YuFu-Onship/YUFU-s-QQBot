import requests

"""
className:masonryContainer
"""


class Pinterest:
    def __init__(self):
        pass
    def main(self):
        pass
    def get_source(self,keyword):
        url=f"https://www.pinterest.com/search/pins/?q={keyword}&rs=typed"
        resp=requests.get(url=url)
        print(resp.text)

if __name__=="__main__":
    p=Pinterest()
    p.get_source(keyword="touhou pc wallpaper")
    pass