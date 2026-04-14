import os
from dotenv import load_dotenv
from langchain_community.chat_models.tongyi import ChatTongyi

load_dotenv()

DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY")

if not DASHSCOPE_API_KEY:
    raise ValueError(
        "\n请先在 .env 文件中设置有效的 DASHSCOPE_API_KEY\n"
        "访问 https://dashscope.console.aliyun.com/ 获取密钥"
    )

model = ChatTongyi(model="deepseek-v3.1", dashscope_api_key=DASHSCOPE_API_KEY)
