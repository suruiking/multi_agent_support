#类型注解
from typing import List, Dict, Any
#记录时间戳
from datetime import datetime
#核心工作流，build_graph()：构建多代理工作流，CustomerServiceState：定义客服流程状态
from graph.workflow import build_graph, CustomerServiceState


class CustomerServiceSystem:
    """多代理客服系统入口"""

  
    def __init__(self):
        print("📦 初始化客服系统...")
        #一次性搭建好客服全流程
        self.graph = build_graph()
        print("✅ 系统初始化完成！")

    #main.py 里所有用户消息，最终都会调用这个方法处理
    #List[Dict]：类型注解 → 格式是「列表里面套字典」
    #-> Dict[str, Any]意思：返回值注解 → 函数最终返回一个字典，键是str，值是any任何类型
    def handle_message(self, message: str, chat_history: List[Dict] = None) -> Dict[str, Any]:
        """处理用户消息，返回回复和元数据"""
        print(f"\n{'='*60}")
        print(f"💬 用户: {message}")
        print('='*60)

    #initial_state是变量，CustomerServiceState自定义模板
        initial_state: CustomerServiceState = {
            "user_message": message,   # 用户消息
            "chat_history": chat_history or [],  # 对话历史
            "intent": "",               # 待识别：用户意图（技术/订单/投诉）
            "confidence": 0.0,          # 待计算：意图识别置信度
            "agent_response": "",       # 待生成：客服代理回复
            "needs_escalation": False,   # 待判断：是否转人工
            "escalation_reason": "",    # 转人工原因
            "quality_score": 0.0,        # 待评分：回复质量
            "metadata": {"timestamp": datetime.now().isoformat()} # 时间戳
        }
       #是放入「用模板做好的、填了初始信息的具体工单」
       #LangGraph开始接管流程
        result = self.graph.invoke(initial_state)

        return {
            # 1. 机器人给用户的文字回复（用户直接看到的话）
            "response": result["agent_response"],
            # 2. 识别出用户想干嘛（技术支持/订单查询/投诉）
            "intent": result["intent"],
            # 3. 识别意图的把握程度（0~1，越高越准）
            "confidence": result["confidence"],
            # 4. 机器人回答的质量评分（0~1，越高越好）
            "quality_score": result["quality_score"],
            # 5. 是否需要转人工客服（True=转，False=不转）
            "escalated": result["needs_escalation"]
        }
