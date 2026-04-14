"""
多代理智能客服系统 - 入口程序

运行方式：
    python main.py
"""


from customer_service import CustomerServiceSystem


#交互式对话函数
def run_interactive(system: CustomerServiceSystem):
    """交互式对话模式"""
    print("\n" + "=" * 60)
    print("💬 交互式对话（输入 quit 退出）")
    print("=" * 60)

    chat_history = []

    while True:
        user_input = input("\n👤 您: ").strip()
        if user_input.lower() == "quit":
            print("\n感谢使用，再见！👋")
            break
        if not user_input:
            continue

        result = system.handle_message(user_input, chat_history)
        print(f"\n🤖 客服: {result['response']}")

        chat_history.append({"role": "user", "content": user_input})
        chat_history.append({"role": "assistant", "content": result["response"]})


#主入口函数
def main():
    print("=" * 60)
    print("🤖 多代理智能客服系统")
    print("=" * 60)

    
      
    # 创建客服系统
    system = CustomerServiceSystem()
    # 再开启交互式对话
    run_interactive(system)  


if __name__ == "__main__":
    main()
