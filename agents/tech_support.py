from typing import List
from langgraph.prebuilt import create_react_agent
from config import model
#常见问题解答工具
from tools.tools import search_faq


class TechSupportAgent:
    """技术支持代理：处理设备故障、使用问题等技术类咨询"""

    SYSTEM_PROMPT = """你是一个专业的技术支持工程师。你的职责是：
1. 分析用户遇到的技术问题
2. 提供清晰的故障排除步骤
3. 使用 search_faq 工具查找相关解决方案
4. 如果问题超出能力范围，建议升级到人工支持

回复要求：
- 语气友好专业
- 步骤清晰有序
- 提供多个可能的解决方案"""

    def __init__(self):
        self.agent = create_react_agent(
            model=model,
            tools=[search_faq],
            prompt=self.SYSTEM_PROMPT
        )

    #（接收问题→返回答案）
    def handle(self, message: str, chat_history: List = None) -> str:
        """处理技术支持请求"""
        result = self.agent.invoke({"messages": [{"role": "user", "content": message}]})
        if result["messages"]:
            return result["messages"][-1].content
        return "抱歉，我暂时无法处理您的问题。建议联系人工客服。"
