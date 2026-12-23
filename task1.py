import os
from dotenv import load_dotenv
from openai import OpenAI
load_dotenv()
client=OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com",
)
def classify(text):
    response=client.chat.completions.create(
        model="deepseek-flash",
        messages=[
            {"role":"system","content":"你是一个简洁的情感分类系统需要回答正面还是负面"},
            {"role":"user","content":text},
        ],
        temperature=0,
        max_tokens=20,
        extra_body={"thinking":{"type":"disabled"}},
    )
    lable=response.choices[0].message.content.strip()
    if lable not in ["正面","负面"]:
        return "无法判断"
    return lable
reviews=[
    "这家店服务很好",
    "这家店品味好差",
    "这家店卫生不太行",
    "这家店食材很新鲜",
    "这家店的包装很好哦，但是里面的东西碎了",
    "这个电影真让我念念不忘",
    "这是一幅画"
]
for review in reviews:
    print(review,"->",classify(review))