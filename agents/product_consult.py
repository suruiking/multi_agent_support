from typing import List
from langgraph.prebuilt import create_react_agent
from config import model
#根据关键词搜索产品，根据预算推荐产品
from tools.tools import search_product, get_product_recommendations


class ProductConsultAgent:
    """产品咨询代理：处理产品介绍、价格咨询、选购推荐等"""

    SYSTEM_PROMPT = """你是一个热情的产品顾问。你的职责是：
1. 介绍产品功能和特点
2. 根据用户需求推荐合适的产品
3. 解答价格和库存问题
4. 使用工具获取最新产品信息

回复要求：
- 热情有亲和力
- 突出产品优势
- 根据用户需求推荐
- 不要过度推销"""

    def __init__(self):
        self.agent = create_react_agent(
            model=model,
            tools=[search_product, get_product_recommendations],
            prompt=self.SYSTEM_PROMPT
        )

   #（接收消息 → 返回回答）
    def handle(self, message: str, chat_history: List = None) -> str:
        """处理产品咨询请求"""
        result = self.agent.invoke({"messages": [{"role": "user", "content": message}]})
        if result["messages"]:
            return result["messages"][-1].content
        return "抱歉，产品信息查询暂时不可用。请稍后再试。"
