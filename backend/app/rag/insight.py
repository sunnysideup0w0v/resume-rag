from collections import defaultdict
from typing import Optional

from langchain_chroma import Chroma
from langchain_openai import ChatOpenAI, OpenAIEmbeddings

from app.rag.intent import parse_insight_intent
from app.memory.memory_store import get_memory


def normalize_role(role: Optional[str]):
    if not role:
        return None

    role = role.lower()

    if "front" in role or "프론트" in role:
        return "frontend"
    if "back" in role or "백엔드" in role:
        return "backend"
    if "full" in role or "풀" in role:
        return "fullstack"

    return role


def insight_resume(question: str, session_id: str):
    """
    Insight Resume Chat
    - 대화 메모리 기반 질의
    - 이력서 RAG
    - 역할/연차 필터
    - 평균 역량 분석
    """

    # =========================
    # 1️⃣ Intent 파싱
    # =========================
    intent = parse_insight_intent(question)

    query_role = normalize_role(intent.get("role"))
    experience_range = intent.get("experience_range")
    target_skills = intent.get("target_skills")
    intent_type = intent.get("intent")

    # =========================
    # 2️⃣ 대화 메모리 로드
    # =========================
    memory = get_memory(session_id)
    chat_history = memory.load_memory_variables({}).get("history", "")

    # =========================
    # 3️⃣ Vector DB 검색
    # =========================
    vectordb = Chroma(
        persist_directory="./chroma_db",
        embedding_function=OpenAIEmbeddings()
    )

    docs = vectordb.similarity_search(
        "developer resume",
        k=50
    )

    if not docs:
        return {
            "summary_text": "관련된 이력서를 찾지 못했습니다.",
            "developers": [],
            "cta": None
        }

    # =========================
    # 4️⃣ 전체 후보 정리
    # =========================
    all_candidates = []
    for doc in docs:
        meta = doc.metadata

        all_candidates.append({
            "name": meta.get("name"),
            "experience": meta.get("experience"),
            "role": meta.get("role"),
            "skills": meta.get("skills", []),
            "contact": meta.get("contact"),
            "content": doc.page_content
        })

    # =========================
    # 5️⃣ 역할 / 연차 필터링
    # =========================
    # filtered_candidates = []

    # for doc in docs:
    #     meta = doc.metadata

    #     exp = meta.get("experience")
    #     doc_role = meta.get("role")

    #     if exp is None:
    #         continue

    #     # 역할 필터
    #     if query_role and doc_role != query_role:
    #         continue

    #     # 연차 필터
    #     if experience_range:
    #         min_exp, max_exp = experience_range
    #         if exp < min_exp or exp > max_exp:
    #             continue

    #     filtered_candidates.append({
    #         "name": meta.get("name"),
    #         "experience": exp,
    #         "role": doc_role,
    #         "skills": meta.get("skills", []),
    #         "contact": meta.get("contact"),
    #         "content": doc.page_content
    #     })
    filtered_candidates = []

    for doc in docs:
        meta = doc.metadata

        # 연차 안전 변환
        try:
            exp = int(meta.get("experience"))
        except (TypeError, ValueError):
            continue

        doc_role = normalize_role(meta.get("role"))

        # 역할 필터
        if role and doc_role != role:
            continue

        # 연차 필터
        if experience_range:
            min_exp, max_exp = experience_range
            if exp < min_exp or exp > max_exp:
                continue

        filtered_candidates.append({
            "name": meta.get("name"),
            "experience": exp,
            "role": doc_role,
            "skills": meta.get("skills", []),
            "contact": meta.get("contact"),
            "content": doc.page_content
        })


    # fallback: 연차 무시하고 role만
    # if not filtered_candidates and query_role:
    #     filtered_candidates = [
    #         c for c in all_candidates
    #         if c["role"] == query_role
    #     ]
    if not filtered_candidates:
        filtered_candidates = [
            {
                "name": c.metadata.get("name"),
                "experience": c.metadata.get("experience"),
                "role": c.metadata.get("role"),
                "skills": c.metadata.get("skills", []),
                "contact": c.metadata.get("contact"),
                "content": c.page_content
            }
            for c in docs
            # if c.metadata.get("role") == intent.get("role")
            if normalize_role(c.metadata.get("role")) == intent.get("role")
        ]

    print("INTENT:", intent)
    print("DOC COUNT:", len(docs))
    print("FILTERED:", len(filtered_candidates))

    print("==== RAW METADATA SAMPLE ====")
    for i, doc in enumerate(docs[:3]):
        print(f"[{i}]", doc.metadata)

    # =========================
    # 6️⃣ LLM 분석 (히스토리 포함)
    # =========================
    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0
    )

    resume_contents = "\n\n".join(
        [c["content"] for c in filtered_candidates]
    )

    skill_text = ", ".join(target_skills) if target_skills else "주요 기술 스택"

    exp_text = (
        f"{experience_range[0]}~{experience_range[1]}년차"
        if experience_range else
        "유사 연차"
    )

    role_text = query_role if query_role else "개발자"

    prompt = f"""
너는 개발자 이력서를 분석하는 커리어 컨설턴트야.

[이전 대화]
{chat_history}

[현재 질문]
{question}

[이력서]
{resume_contents}

위 이력서를 기준으로 아래를 분석해줘.

- {skill_text} 평균 활용 수준
- 해당 연차 개발자들이 수행 가능한 실무 업무 범위

간결하고 인사이트 위주로 작성해줘.
"""

    analysis_result = llm.invoke(prompt).content

    # =========================
    # 7️⃣ 메모리 저장
    # =========================
    memory.save_context(
        {"input": question},
        {"output": analysis_result}
    )

    # =========================
    # 8️⃣ 응답 정리 (프론트 안전)
    # =========================
    summary_text = f"""
[{exp_text} {role_text} 분석 요약]

{analysis_result}
""".strip()

    return {
        "summary_text": summary_text,   # ✅ 프론트에서 바로 렌더링 가능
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
        "cta": "참고된 개발자들과 커피챗을 진행해볼까요?"
    }
