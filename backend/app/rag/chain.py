from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.chains import RetrievalQA

def build_chain(retriever):
    prompt = PromptTemplate(
        input_variables=["context", "question"],
        template="""
너는 채용 담당자를 돕는 AI다.
아래 이력서를 근거로 판단하라.
왜 적합한지 설명하고 인용 문장을 포함하라.

이력서:
{context}

질문:
{question}
"""
    )

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    return RetrievalQA.from_chain_type(
        llm=llm,
        retriever=retriever,
        chain_type_kwargs={"prompt": prompt},
        return_source_documents=True
    )
