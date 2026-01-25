from pathlib import Path
import json

from langchain.schema import Document
from langchain_community.document_loaders import PDFPlumberLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma


# ================================
# Path 설정
# ================================
RESUMES_DIR = Path("resumes")
NORMALIZED_DIR = RESUMES_DIR / "normalized"
CHROMA_DIR = Path("chroma_db")


# ================================
# Metadata 로더
# ================================
def load_metadata(meta_path: Path) -> dict:
    """
    metadata.txt 형식:
    {'name': '강하은', 'experience': 8, ...}
    """
    with open(meta_path, "r", encoding="utf-8") as f:
        content = f.read().strip()

    # 내부 데이터이므로 eval 허용
    return eval(content)


# ================================
# Ingest 함수
# ================================
def ingest_pdf():
    if not NORMALIZED_DIR.exists():
        raise FileNotFoundError(
            f"정규화된 이력서 폴더가 없습니다: {NORMALIZED_DIR.resolve()}"
        )

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=600,
        chunk_overlap=100
    )

    all_docs: list[Document] = []

    # 사람 단위 ingest
    for person_dir in NORMALIZED_DIR.iterdir():
        if not person_dir.is_dir():
            continue

        pdf_path = person_dir / "resume.pdf"
        meta_path = person_dir / "metadata.txt"

        if not pdf_path.exists() or not meta_path.exists():
            print(f"⚠️ skip: {person_dir.name} (pdf 또는 metadata 없음)")
            continue

        metadata = load_metadata(meta_path)

        # PDF 로드
        pdf_docs = PDFPlumberLoader(str(pdf_path)).load()
        split_docs = splitter.split_documents(pdf_docs)

        # 모든 chunk에 metadata 병합
        # for doc in split_docs:
        #     doc.metadata = {
        #         **doc.metadata,  # source, page 유지
        #         "name": metadata.get("name"),
        #         "experience": metadata.get("experience"),
        #         "role": metadata.get("role"),
        #         "skills": metadata.get("skills", []),
        #         "contact": metadata.get("contact"),
        #     }
        #     all_docs.append(doc)
        for doc in split_docs:
            doc.metadata = {
                **doc.metadata,  # source, page 유지
                "name": metadata.get("name"),
                "experience": metadata.get("experience"),
                "role": metadata.get("role"),
                "skills": ", ".join(metadata.get("skills", [])),
                "contact": metadata.get("contact"),
                "email": metadata.get("email"),
            }
            all_docs.append(doc)

    if not all_docs:
        raise ValueError("ingest할 문서가 없습니다.")

    # Vector DB 생성
    vectordb = Chroma.from_documents(
        documents=all_docs,
        embedding=OpenAIEmbeddings(),
        persist_directory=str(CHROMA_DIR)
    )

    vectordb.persist()

    print(f"✅ Ingest 완료: {len(all_docs)} chunks 저장됨")


# ================================
# 실행용
# ================================
if __name__ == "__main__":
    ingest_pdf()

# from pathlib import Path

# from langchain_community.document_loaders import DirectoryLoader, PDFPlumberLoader
# from langchain.text_splitter import RecursiveCharacterTextSplitter
# from langchain_openai import OpenAIEmbeddings
# from langchain_community.vectorstores import Chroma


# # ================================
# # Path 설정
# # uvicorn app.main:app 실행 기준 → CWD = backend/
# # ================================
# RESUMES_DIR = Path("resumes")
# NORMALIZED_DIR = RESUMES_DIR / "normalized"
# CHROMA_DIR = Path("chroma_db")


# def ingest_pdf():
#     """
#     new_resumes/normalized/{이름}/resume.pdf
#     구조를 전부 읽어서 벡터 DB(Chroma)에 저장
#     """

#     # 1️⃣ normalized 디렉토리 존재 체크
#     if not NORMALIZED_DIR.exists():
#         raise FileNotFoundError(
#             f"정규화된 이력서 폴더가 없습니다: {NORMALIZED_DIR.resolve()}"
#         )

#     # 2️⃣ 모든 resume.pdf 로드
#     loader = DirectoryLoader(
#         path=str(NORMALIZED_DIR),
#         glob="**/resume.pdf",
#         loader_cls=PDFPlumberLoader
#     )

#     docs = loader.load()

#     if not docs:
#         raise ValueError("ingest할 PDF 문서가 없습니다.")

#     # 3️⃣ 텍스트 분할
#     splitter = RecursiveCharacterTextSplitter(
#         chunk_size=600,
#         chunk_overlap=100
#     )
#     split_docs = splitter.split_documents(docs)

#     # 4️⃣ Embedding
#     embeddings = OpenAIEmbeddings()

#     # 5️⃣ Vector DB 생성 및 저장
#     vectordb = Chroma.from_documents(
#         documents=split_docs,
#         embedding=embeddings,
#         persist_directory=str(CHROMA_DIR)
#     )

#     vectordb.persist()

#     print(f"✅ Ingest 완료: {len(split_docs)} chunks 저장됨")


# # from langchain_community.document_loaders import PDFPlumberLoader
# # from langchain.text_splitter import RecursiveCharacterTextSplitter
# # from langchain_openai import OpenAIEmbeddings
# # from langchain_community.vectorstores import Chroma

# # def ingest_pdf():
# #     loader = PDFPlumberLoader("resumes/sample")
# #     docs = loader.load()

# #     splitter = RecursiveCharacterTextSplitter(
# #         chunk_size=600,
# #         chunk_overlap=100
# #     )
# #     split_docs = splitter.split_documents(docs)

# #     embeddings = OpenAIEmbeddings()

# #     Chroma.from_documents(
# #         split_docs,
# #         embedding=embeddings,
# #         persist_directory="chroma_db"
# #     ).persist()
