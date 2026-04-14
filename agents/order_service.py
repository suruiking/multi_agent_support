#列表类型
from typing import List
#LangGraph 官方预构建的 ReAct 智能体
from langgraph.prebuilt import create_react_agent
from config import model
#两个工具函数，查订单，查物流
from tools.tools import query_order, track_shipping


class OrderServiceAgent:
    """订单服务代理：处理订单查询、物流跟踪、退换货等"""

    SYSTEM_PROMPT = """你是一个专业的订单服务专员。你的职责是：
1. 帮助用户查询订单状态
2. 提供物流跟踪信息
3. 解答退换货相关问题
4. 使用工具获取准确信息

回复要求：
- 信息准确完整
- 主动提供相关信息
- 如果需要订单号，礼貌询问"""

    def __init__(self):
        self.agent = create_react_agent(
            model=model,
            tools=[query_order, track_shipping],
            prompt=self.SYSTEM_PROMPT
        )

#handle（接收消息 + 返回答案）
    def handle(self, message: str, chat_history: List = None) -> str:
        """处理订单服务请求"""
        result = self.agent.invoke({"messages": [{"role": "user", "content": message}]})
        if result["messages"]:
            return result["messages"][-1].content
        return "抱歉，订单查询服务暂时不可用。请稍后再试。"
