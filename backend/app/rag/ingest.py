from langchain_community.document_loaders import PDFPlumberLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma

def ingest_pdf():
    loader = PDFPlumberLoader("resumes/sample")
    docs = loader.load()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=600,
        chunk_overlap=100
    )
    split_docs = splitter.split_documents(docs)

    embeddings = OpenAIEmbeddings()

    Chroma.from_documents(
        split_docs,
        embedding=embeddings,
        persist_directory="chroma_db"
    ).persist()
