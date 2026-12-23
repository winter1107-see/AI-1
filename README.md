# AI Agent 阶段项目

## 任务清单
任务1：大模型 API 初体验——文本情感分类(已完成)
任务2：RAG 基础——检索增强问答系统(已完成)
任务3：ReAct 智能体——工具调用入门(已完成)
任务4：AI 智能体核心术语表

## 项目结构

```text
task 1/task1.py    任务1：文本情感分类
task 2/task2.py    任务2：RAG 问答
task 2/data/       任务2的文档
task3/task3.py     任务3：ReAct 工具调用
docs/              学习笔记与术语表

```


## 环境准备
1.创建并激活虚拟环境：

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1

2.安装依赖：
   pip install -r requirements.txt
   ```

把 `.env.example` 复制为 `.env`，填入 `DEEPSEEK_API_KEY`。任务2还会用到 `ZHIPU_API_KEY`。

## 运行任务1

```powershell
python task1.py
```

示例输出：

```text
这家店服务很好 -> 正面
这家店卫生不太行 -> 负面
```
## 运行任务2

```powershell
python "task 2/task2.py"
```

任务2流程：

1.加载 `task 2/data` 下三个文本文件
2.用 `RecursiveCharacterTextSplitter` 切分文档
3.用智谱 `embedding-3` 将文本块向量化，存入 `InMemoryVectorStore`
4.检索与问题最相关的 2 个片段
5.交给 DeepSeek `deepseek-flash` 生成回答

## 运行任务3

```powershell
python "task3/task3.py"
```

任务3流程：

用 LangGraph 的 StateGraph 建立状态图，包含 agent 和 tools 两个节点。
agent 节点调用绑定了 calculator 工具的 DeepSeek 模型，由模型判断这道题是否需要计算。
如果模型返回 tool_calls，表示需要调用工具，条件边会把流程路由到 tools 节点；如果没有工具调用，流程直接结束。
tools 节点执行计算，例如把 23 × 17 算成 391.0，然后把结果以 ToolMessage 的形式返回给 agent。
模型读取工具结果并生成最终回答；当模型不再返回新的工具调用时，循环结束，整个流程结束。

说明
``text
为避免模型无限循环调用工具，调用 graph.invoke 时设置了 recursion_limit=10。