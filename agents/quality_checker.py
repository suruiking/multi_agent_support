from typing import Dict, Any
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from config import model
from utils.helpers import safe_parse_json


class QualityChecker:
    """质量检查器：评估代理回复质量，决定是否需要人工升级"""

    def __init__(self):
        self.llm = model
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """你是客服质量检查专家。评估客服回复的质量。

评估维度：
1. 相关性（0-25分）：回复是否针对用户问题
2. 完整性（0-25分）：是否提供了足够的信息
3. 专业性（0-25分）：语言是否专业得体
4. 有用性（0-25分）：是否真正帮助到用户

返回格式（JSON）：
{{"total_score": 0-100, "needs_escalation": true/false, "reason": "评估说明"}}

只返回JSON。"""),
             #两个占位符，必须传参数
            ("human", "用户问题：{user_message}\n客服回复：{agent_response}\n\n请评估：")
        ])

  #核心质检方法 check
    def check(self, user_message: str, agent_response: str) -> Dict[str, Any]:
        """检查回复质量，返回评分和是否需要升级"""
        chain = self.prompt | self.llm | StrOutputParser()
        result = chain.invoke({
            "user_message": user_message,
            "agent_response": agent_response
        })
        # 3. 兜底默认值：解析失败时用这个结果
        default = {"total_score": 60, "needs_escalation": False, "reason": "评估完成"}
        # 4. 安全解析JSON并返回
        return safe_parse_json(result, default)
