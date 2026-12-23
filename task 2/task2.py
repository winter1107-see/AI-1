import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langchain_community.embeddings import ZhipuAIEmbeddings
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

data_dir=Path(__file__).resolve().parent/"data"
ROOT_DIR=Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR/".env")

llm = ChatOpenAI(
    model="deepseek-flash",
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com",
    temperature=0,
    extra_body={"thinking": {"type": "disabled"}},
)

prompt = ChatPromptTemplate.from_messages([
    ("system", "你是资料问答助手。只能根据提供的资料回答问题；资料足够就简洁回答，资料不足就回答“根据提供的资料无法回答”。不要编造。"),
    ("human", "资料：\n{context}\n\n问题：{question}"),
])

chain = prompt | llm

documents=[]
for path in sorted(data_dir.glob("*.txt")):
    loader=TextLoader(str(path),encoding="utf-8")
    documents.extend(loader.load())

print(f"原始文档数：{len(documents)}")

splitter=RecursiveCharacterTextSplitter(
    chunk_size=200,
    chunk_overlap=50,
    separators=["\n\n","\n","。","！","？","；","，"," ",""],
)
chunks=splitter.split_documents(documents)
print(f"切分后的块数:{len(chunks)}")

for i,chunk in enumerate(chunks,start=1):
    print("-"*40)
    print(f"第{i}块，来源：{Path(chunk.metadata['source']).name}")
    print(chunk.page_content)
    
embeddings=ZhipuAIEmbeddings(
    model="embedding-3",
    api_key=os.getenv("ZHIPU_API_KEY"),
)
vector_store=InMemoryVectorStore.from_documents(chunks,embeddings)
questions=[
    "青禾自习咖啡馆几点关门？",
    "学生有什么优惠吗？",
]
for question in questions:
    print("\n"+ "-"*40)
    print("问题：",question )
    results=vector_store.similarity_search(question,k=2)
    for i,doc in enumerate(results,start=1):
        print(f"[{i}]来源:{Path(doc.metadata['source']).name}")
        print(doc.page_content)
        context = "\n\n".join(doc.page_content for doc in results)
    answer = chain.invoke({"context": context, "question": question})
    print("回答：", answer.content)