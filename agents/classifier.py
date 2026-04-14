from typing import Dict, Any
#提示词模板
from langchain_core.prompts import ChatPromptTemplate
#纯化为普通字符串
from langchain_core.output_parsers import StrOutputParser
#导入模型
from config import model
#自定义安全 JSON 解析工具：
from utils.helpers import safe_parse_json

"""意图分类器：分析用户消息并路由到对应代理"""
class IntentClassifier:

    def __init__(self):
        self.llm = model
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """你是一个意图分类专家。分析用户消息并返回意图分类。

可选意图：
- tech_support: 技术问题、故障排除、使用帮助
- order_service: 订单查询、物流跟踪、退换货
- product_consult: 产品咨询、价格询问、功能介绍
- escalate: 投诉、无法理解、需要人工

返回格式（JSON）：
{{"intent": "意图类型", "confidence": 0.0-1.0, "reason": "分类原因"}}

只返回JSON，不要其他内容。"""),
            ("human", "{message}")
        ])

    def classify(self, message: str) -> Dict[str, Any]:
        """分类用户意图，返回 intent / confidence / reason"""
        chain = self.prompt | self.llm | StrOutputParser()
        result = chain.invoke({"message": message})

          # 3. 定义默认结果：解析失败时，直接转人工
        default = {"intent": "escalate", "confidence": 0.5, "reason": "解析失败"}
         # 4. 安全解析AI返回的JSON字符串
        parsed = safe_parse_json(result, default)

        if "intent" not in parsed:
            return default
        return parsed
