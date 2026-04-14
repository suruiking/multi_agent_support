# 类型注解，规范数据格式
from typing import List, Dict, Any, TypedDict, Literal
# 时间
from datetime import datetime
# LangGraph核心：工作流、开始/结束节点
from langgraph.graph import StateGraph, START, END
# 导入所有智能代理（客服工人）
from agents import (
    IntentClassifier,    # 意图识别器
    TechSupportAgent,    # 技术支持客服
    OrderServiceAgent,   # 订单服务客服
    ProductConsultAgent, # 产品咨询客服
    QualityChecker,  # 质量检查员
)


#固定客服工单模板。所有代理都按这个模板
class CustomerServiceState(TypedDict):
    """客服系统状态"""
    user_message: str   # 用户消息
    chat_history: List[Dict[str, str]] # 对话历史
    intent: str    # 识别的意图（技术/订单/产品）
    confidence: float  # 识别置信度
    agent_response: str   # 机器人回复
    needs_escalation: bool  # 是否转人工
    escalation_reason: str  # 转人工原因
    quality_score: float    # 回复质量分
    metadata: Dict[str, Any]  # 元数据（时间等）


#转人工固定回复
ESCALATION_MESSAGE = """非常抱歉，您的问题需要人工客服来处理。

我已经为您转接人工客服，请稍候...

在等待期间，您也可以：
1. 拨打客服热线：400-xxx-xxxx
2. 发送邮件至：support@example.com
3. 工作日 9:00-18:00 在线客服响应更快

感谢您的耐心等待！"""

#-> StateGraph返回已经编译好、可以直接运行的工作流引擎
def build_graph() -> StateGraph:
    """构建并返回编译好的 LangGraph 工作流"""

   #初始化所有智能代理
    classifier = IntentClassifier()# 意图识别员
    tech_agent = TechSupportAgent()# 技术客服
    order_agent = OrderServiceAgent()# 订单客服
    product_agent = ProductConsultAgent() # 产品客服
    quality_checker = QualityChecker() # 质检员

    # ---- 节点函数 ----
    #每个函数就是流水线上的一个工位，接收工单→处理→修改工单→传给下一个工位

  #意图识别 classify_intent，判断用户想干嘛（技术 / 订单 / 产品 / 投诉），返回工单
    def classify_intent(state: CustomerServiceState) -> CustomerServiceState:
        print("🔍 分析用户意图...")
        result = classifier.classify(state["user_message"])
        #有结果用intent，没有就转人工保底
        state["intent"] = result.get("intent", "escalate")
        #同理
        state["confidence"] = result.get("confidence", 0.5)
        print(f"   意图: {state['intent']} (置信度: {state['confidence']:.2f})")
        return state

   #路由函数：决定流程走哪条分支
    def route_to_agent(state: CustomerServiceState) -> Literal["tech_support", "order_service", "product_consult", "escalate"]:
        if state["confidence"] < 0.6:
            return "escalate"
        return state["intent"] if state["intent"] in ("tech_support", "order_service", "product_consult") else "escalate"


  #技术客服处理
    def tech_support_handler(state: CustomerServiceState) -> CustomerServiceState:
        print("🔧 技术支持代理处理中...")
        state["agent_response"] = tech_agent.handle(state["user_message"])
        return state

  # 订单客服处理
    def order_service_handler(state: CustomerServiceState) -> CustomerServiceState:
        print("📦 订单服务代理处理中...")
        state["agent_response"] = order_agent.handle(state["user_message"])
        return state
   
   # 产品客服处理
    def product_consult_handler(state: CustomerServiceState) -> CustomerServiceState:
        print("🛍️ 产品咨询代理处理中...")
        state["agent_response"] = product_agent.handle(state["user_message"])
        return state

  #第一次转人工
    def escalate_handler(state: CustomerServiceState) -> CustomerServiceState:
        print("👤 升级到人工客服...")
        state["needs_escalation"] = True
        state["escalation_reason"] = "意图识别置信度低或用户要求人工服务"
        state["agent_response"] = ESCALATION_MESSAGE
        return state
    
    #给 AI 回复打分体检，不通过转人工
    def quality_check(state: CustomerServiceState) -> CustomerServiceState:
        print("✅ 执行质量检查...")
        result = quality_checker.check(state["user_message"], state["agent_response"])
        state["quality_score"] = result.get("total_score", 0) / 100
        if result.get("needs_escalation", False) or state["quality_score"] < 0.6:
            state["needs_escalation"] = True
            state["escalation_reason"] = result.get("reason", "质量检查未通过")
        print(f"   质量评分: {state['quality_score']:.2f}")
        return state

  #分叉路口，决定走人工还是直接回复
    def should_escalate(state: CustomerServiceState) -> Literal["escalate_final", "respond"]:
        return "escalate_final" if state.get("needs_escalation", False) else "respond"

 #二次分支后转人工
    def final_escalate(state: CustomerServiceState) -> CustomerServiceState:
        state["agent_response"] += "\n\n---\n⚠️ 系统提示：建议您联系人工客服以获得更好的服务。"
        return state

#respond：合格直接回复用户
    def respond(state: CustomerServiceState) -> CustomerServiceState:
        return state

    # ---- 构建图 ----
  
  # 1. 创建工作流，绑定工单模板
    graph = StateGraph(CustomerServiceState)
  
  # 2. 添加所有工位（节点）
    graph.add_node("classify", classify_intent)
    graph.add_node("tech_support", tech_support_handler)
    graph.add_node("order_service", order_service_handler)
    graph.add_node("product_consult", product_consult_handler)
    graph.add_node("escalate", escalate_handler)
    graph.add_node("quality_check", quality_check)
    graph.add_node("escalate_final", final_escalate)
    graph.add_node("respond", respond)


   #开始节点
    graph.add_edge(START, "classify")

    # 4. 条件分叉：识别后分给不同客服
    graph.add_conditional_edges(
        #起始
        "classify",
        #路由函数
        route_to_agent,
        {   #其实就是键值
            "tech_support": "tech_support",# 走技术客服
            "order_service": "order_service",# 走订单客服
            "product_consult": "product_consult",# 走产品客服
            "escalate": "escalate",  # 直接转人工
        }
    )
    # 5. 所有客服处理完 → 质检（两个节点）
    graph.add_edge("tech_support", "quality_check")
    graph.add_edge("order_service", "quality_check")
    graph.add_edge("product_consult", "quality_check")
    graph.add_edge("escalate", END)
    # 6. 质检后再次分叉：转人工 / 直接回复
    graph.add_conditional_edges(
        #质检开头起始
        "quality_check",
        should_escalate,
        {"escalate_final": "escalate_final", # 质检不合格 → 最终转人工
        "respond": "respond"                 # 质检合格 → 直接回复
        }
    )
    graph.add_edge("escalate_final", END)  #重点
    graph.add_edge("respond", END)

# 7. 编译流水线 → 生成可运行的引擎
    return graph.compile()
