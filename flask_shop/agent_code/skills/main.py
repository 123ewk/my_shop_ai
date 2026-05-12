"""入口 — 构建 ReAct Agent"""

from .agent import Agent


def build_agent() -> Agent:
    """构建并返回 Agent 实例"""
    return Agent()


def main():
    """CLI 交互入口"""
    agent = build_agent()

    print("=" * 50)
    print("🤖 Agent 已启动（输入 exit 退出）")
    print("=" * 50)
    print("可用工具：web_search / fetch_url / get_table_schema / execute_sql / execute_python")
    print("-" * 50)

    while True:
        try:
            user_input = input("\n👤 你：").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if not user_input:
            continue
        if user_input.lower() in ("exit", "quit", "q"):
            print("再见！")
            break

        print(f"\n🤖 Agent：", end="")
        try:
            result = agent.run(user_input, verbose=True)
            print(result)
        except Exception as e:
            print(f"发生错误：{e}")


if __name__ == "__main__":
    main()
