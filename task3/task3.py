import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.graph import MessagesState, START, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")


llm = ChatOpenAI(
    model="deepseek-flash",
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com",
    temperature=0,
    extra_body={"thinking": {"type": "disabled"}},
)


@tool
def calculator(a: float, b: float, operation: str) -> str:
    """对两个数字进行基础算术运算。

    operation 只能填 add、subtract、multiply、divide。
    """
    op = operation.strip().lower()

    if op in ("add", "+", "加", "加法"):
        return str(a + b)
    if op in ("subtract", "-", "减", "减法"):
        return str(a - b)
    if op in ("multiply", "mul", "*", "×", "乘", "乘法"):
        return str(a * b)
    if op in ("divide", "div", "/", "÷", "除", "除法"):
        if b == 0:
            return "除数不能为0"
        return str(a / b)

    return f"不支持的运算类型：{operation}"


tools = [calculator]
llm_with_tools = llm.bind_tools(tools)


def agent_node(state: MessagesState):
    messages = [
        SystemMessage(
            content=(
                "你是一个会使用工具的助手。"
                "遇到任何算术计算时必须调用 calculator 工具，不要自己心算。"
                "拿到工具结果后再给出最终回答。"
            )
        ),
        *state["messages"],
    ]
    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}


builder = StateGraph(MessagesState)
builder.add_node("agent", agent_node)
builder.add_node("tools", ToolNode(tools))
builder.add_edge(START, "agent")
builder.add_conditional_edges("agent", tools_condition)
builder.add_edge("tools", "agent")

graph = builder.compile()


def run_agent(question: str) -> None:
    print("\n" + "=" * 50)
    print("用户：", question)

    result = graph.invoke(
        {"messages": [HumanMessage(content=question)]},
        config={"recursion_limit": 10},
    )

    for message in result["messages"]:
        if message.type == "human":
            print(f"[user] {message.content}")
        elif message.type == "ai":
            if getattr(message, "tool_calls", None):
                for call in message.tool_calls:
                    print(f"[assistant -> tool] {call['name']} {call['args']}")
            if message.content:
                print(f"[assistant] {message.content}")
        elif message.type == "tool":
            print(f"[tool result] {message.content}")


run_agent("23 乘以 17 等于多少？")
run_agent("你好，请用一句话介绍你自己。")