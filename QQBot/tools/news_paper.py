from newspaper import Article

class ReadArticle:
    def __init__(self):
        pass
    def read(self,url)->list:
        article=Article(url=url,language="zh")
        article.download()
        article.parse()
        
        articles=[]
        article_data = {
            "标题": article.title,
            "作者": article.authors,
            "发布时间": article.publish_date,
            "正文": article.text[:1000],
        }
        articles.append(article_data)
        return articles
if __name__=="__main__":
    test=ReadArticle()
    a=test.read("https://www.news.cn/fortune/20250417/50c6b9ba250941ddad7786334c197cf0/c.html")
    print(a)