from collections import defaultdict
from langchain_chroma import Chroma
from langchain_openai import ChatOpenAI, OpenAIEmbeddings

from app.rag.intent import parse_insight_intent

from typing import Optional

def normalize_role(role: Optional[str]):
    if not role:
        return None
    
    role = role.lower()
    
    if "front" in role or "프론트" in role:
        return "frontend"
    if "back" in role or "백엔드" in role:
        return "backend"
    if "full" in role or "풀스택" in role:
        return "fullstack"
    
    return role


def insight_resume(question: str):
    """
    사용자 질문을 기반으로
    1. 질문 intent 파싱
    2. Vector DB 검색
    3. 역할 / 연차 필터링
    4. 평균 기술 수준 분석
    5. 커피챗 후보 개발자 리스트 반환
    """

    # =========================
    # 1️⃣ 질문 Intent 파싱
    # =========================
    intent = parse_insight_intent(question)

    # role = intent.get("role")    
    role = normalize_role(intent.get("role"))           # frontend | backend | fullstack
    experience_range = intent.get("experience_range")  # [min, max]
    target_skills = intent.get("target_skills")  # ["React", "TypeScript", ...]
    intent_type = intent.get("intent")

    # =========================
    # 2️⃣ Vector DB 로드
    # =========================
    embeddings = OpenAIEmbeddings()

    vectordb = Chroma(
        persist_directory="./chroma_db",
        embedding_function=embeddings
    )

    # =========================
    # 3️⃣ 질문 기반 이력서 검색
    # =========================
    docs = vectordb.similarity_search(
      "developer resume",
      k=50
    )

    if not docs:
        return {
            "summary": "관련된 이력서를 찾지 못했습니다.",
            "developers": [],
            "cta": None
        }

    # =========================
    # 4️⃣ 역할 / 연차 기반 필터링
    # =========================
    all_candidates = []
    for doc in docs:
        meta = doc.metadata
        experience = meta.get("experience")
        role = meta.get("role")

        all_candidates.append({
            "name": meta.get("name"),
            "experience": experience,
            "role": role,
            "skills": meta.get("skills", []),
            "contact": meta.get("contact"),
            "content": doc.page_content
        })

    filtered_candidates = []
    for doc in docs:
        meta = doc.metadata

        exp = meta.get("experience")
        doc_role = meta.get("role")

        if exp is None:
            continue

        # 역할 필터
        if role and doc_role != role:
            continue

        # 연차 필터
        if experience_range:
            min_exp, max_exp = intent["experience_range"]
            if experience < min_exp or experience > max_exp:
                continue

        filtered_candidates.append({
            "name": meta.get("name"),
            "experience": exp,
            "role": doc_role,
            "skills": meta.get("skills", []),
            "contact": meta.get("contact"),
            "content": doc.page_content
        })

    # if not filtered_candidates:
    #     return {
    #         "summary": "조건에 맞는 이력서를 찾지 못했습니다.",
    #         "developers": [],
    #         "cta": None
    #     }
    if not filtered_candidates:
    # 같은 role만이라도 다시 모으기
        filtered_candidates = [
            c for c in all_candidates
            if c["role"] == intent["role"]
        ]


    # =========================
    # 5️⃣ LLM 평균 수준 분석
    # =========================
    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0
    )

    resume_contents = "\n\n".join(
        [c["content"] for c in filtered_candidates]
    )

    skill_text = (
        ", ".join(target_skills)
        if target_skills else
        "주요 기술 스택"
    )

    exp_text = (
        f"{experience_range[0]}~{experience_range[1]}년차"
        if experience_range else
        "유사 연차"
    )

    role_text = role if role else "개발자"

    prompt = f"""
아래는 {exp_text} {role_text} 개발자들의 이력서 내용입니다.

질문:
{question}

이 이력서들을 기준으로,
- {skill_text} 활용 수준의 평균
- 해당 연차 개발자들이 수행 가능한 실무 업무 범위
를 분석해 주세요.

결과는 아래 형식으로 작성해주세요:

- 평균 활용 수준:
- 가능한 업무 범위:
"""

    analysis_result = llm.invoke(prompt).content

    # =========================
    # 6️⃣ 응답 정리
    # =========================
    return {
        "summary": {
            "experience_group": exp_text,
            "role": role_text,
            "analysis": analysis_result
        },
        "developers": [
            {
                "name": c["name"],
                "experience": c["experience"],
                "role": c["role"],
                "skills": c["skills"],
                "contact": c["contact"]
            }
            for c in filtered_candidates
        ],
        "cta": "참고된 이력서의 개발자들과 커피챗을 진행해볼까요?"
    }
