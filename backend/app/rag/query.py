from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings
from app.rag.chain import build_chain

def query_resume(query: str):
    embeddings = OpenAIEmbeddings()

    vectorstore = Chroma(
        persist_directory="chroma_db",
        embedding_function=embeddings
    )

    retriever = vectorstore.as_retriever(search_kwargs={"k": 5})
    chain = build_chain(retriever)

    result = chain.invoke({"query": query})

    return {
        "answer": result["result"],
        "sources": [d.page_content for d in result["source_documents"]]
    }
