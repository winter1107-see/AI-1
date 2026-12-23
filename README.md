# AI Agent 阶段项目

## 任务清单
任务1：大模型 API 初体验——文本情感分类(已完成)
任务2：RAG 基础——检索增强问答系统(已完成)
任务3：ReAct 智能体——工具调用入门
任务4：AI 智能体核心术语表

## 项目结构

```text
task 1/task1.py    任务1：情感分类
task 2/task2.py    任务2：RAG 问答
task 2/data/       RAG 使用的三个文本文件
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