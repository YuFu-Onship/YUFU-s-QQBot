import time
from google import genai
from google.genai import types

from datetime import datetime

broswer_function={
    "name":"search_info",
    "description":"从浏览器上获取信息",
    "parameters":{
        "type":"object",
        "properties":{
            "keyword":{
                "type":"string",
                "description":"需要搜索的关键词",
            }
        },
        "required":["keyword"]
    }
}
get_date_function={
    "name":"get_date",
    "description":"获得当前时间",
    "parameters":{
        "type":"object",
        "properties":{
        },
        "required":[]
    }
}

client=genai.Client(api_key="")
tools=types.Tool(function_declarations=[broswer_function,get_date_function])
config=types.GenerateContentConfig(tools=[tools])




def search_info(keyword:str)->str:
    result="MicroProse 是一家成立于 1982 年的美国游戏公司，因开发《文明》、《X-COM》、《飞行模拟器》等著名游戏而闻名。"
    return result

def get_date()->str:
    current_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return current_time

func_dict={
    "search_info":search_info,
    "get_date":get_date
}



# 正确的消息格式
messages = ["1.告诉我有关microprose的信息,2.告诉我现在几点了"]

while True:
    response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=messages,
        config=config
    )
    
    if response.candidates[0].content.parts[0].function_call:
        function_call = response.candidates[0].content.parts[0].function_call
        func_name = function_call.name
        func_args = function_call.args
        
        print("func_name:", func_name)
        print("func_args:", func_args)
        
        if func_name in func_dict:
            func_result = func_dict[func_name](**func_args)
            print("process:", func_result)
            
            func_message=f"你刚刚调用了<{func_name}>,返回的结果是<{func_result}>"
            messages.append(func_message)
            
            print("Updated messages:", messages)
        
        else:
            print(f"Error: Function {func_name} not found.")
            break
            
    else:
        print("Empty response or no parts. Exiting.")
        print(response.text)
        break

    print("Waiting for 3 seconds...")
    time.sleep(3)