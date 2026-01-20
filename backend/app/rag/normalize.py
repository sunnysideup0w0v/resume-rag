import os
import shutil
import re
import json
from pathlib import Path
from typing import Dict

from langchain_community.document_loaders import PDFPlumberLoader
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

BASE_DIR = Path("resumes")
SAMPLE_DIR = BASE_DIR / "sample"
NORMALIZED_DIR = BASE_DIR / "normalized"


# def extract_metadata_from_text(text: str) -> Dict:
#     """
#     LLM을 이용해 이력서 텍스트에서 구조화된 메타데이터 추출
#     """
#     llm = ChatOpenAI(
#         model="gpt-4o-mini",
#         temperature=0
#     )

#     prompt = ChatPromptTemplate.from_template("""
# 아래는 개발자 이력서 텍스트입니다.

# {text}

# 다음 정보를 JSON 형식으로 추출해주세요:

# - name: 이름
# - experience: 개발 경력 (숫자만, 단위: 년)
# - role: backend / frontend / fullstack 중 하나
# - skills: 기술 스택 배열
# - contact: 이메일 또는 연락처

# JSON 이외의 설명은 하지 마세요.
# """)

#     response = llm.invoke(
#         prompt.format_messages(text=text)
#     ).content

#     return eval(response)

def extract_metadata_from_text(text: str) -> Dict:
    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0
    )

    prompt = ChatPromptTemplate.from_template("""
아래는 개발자 이력서 텍스트입니다.

{text}

다음 정보를 JSON 형식으로 추출해주세요:

- name: 이름
- experience: 개발 경력 (숫자만, 단위: 년)
- role: backend / frontend / fullstack 중 하나
- skills: 기술 스택 배열
- contact: 이메일 또는 연락처

⚠️ 반드시 순수 JSON만 반환하세요.
⚠️ ```json 같은 마크다운은 절대 포함하지 마세요.
""")

    response = llm.invoke(
        prompt.format_messages(text=text)
    ).content.strip()

    # 🔥 1. ```json ``` 제거
    response = re.sub(r"```json|```", "", response).strip()

    # 🔥 2. JSON 파싱
    try:
        return json.loads(response)
    except json.JSONDecodeError as e:
        raise ValueError(f"LLM JSON 파싱 실패:\n{response}") from e



def normalize_resumes():
    """
    sample 폴더에 있는 PDF 이력서를
    → 사람별 폴더로 정규화
    """
    if not SAMPLE_DIR.exists():
        raise FileNotFoundError("resumes/sample 폴더가 없습니다.")

    NORMALIZED_DIR.mkdir(parents=True, exist_ok=True)

    for pdf_file in SAMPLE_DIR.glob("*.pdf"):
        loader = PDFPlumberLoader(str(pdf_file))
        docs = loader.load()

        full_text = "\n".join([doc.page_content for doc in docs])

        metadata = extract_metadata_from_text(full_text)

        name = metadata["name"]
        person_dir = NORMALIZED_DIR / name

        person_dir.mkdir(exist_ok=True)

        # PDF 이동
        target_pdf = person_dir / "resume.pdf"
        shutil.copy(pdf_file, target_pdf)

        # 메타데이터 저장
        metadata_path = person_dir / "metadata.txt"
        metadata_path.write_text(
            str(metadata),
            encoding="utf-8"
        )

    print("✅ Resume normalization completed.")
