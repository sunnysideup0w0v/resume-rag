from collections import defaultdict
from typing import Optional

from langchain_chroma import Chroma
from langchain_openai import ChatOpenAI, OpenAIEmbeddings

from app.rag.intent import parse_insight_intent
from app.memory.memory_store import get_memory
from app.prompts.learning_path import build_learning_path_prompt
from app.prompts.level_comparison import build_level_comparison_prompt
from app.prompts.career_insight import build_career_insight_prompt
from app.rag.summary import build_conversation_summary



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
    if "unity" in role or "유니티" in role:
        return "unity"

    return role

def normalize_experience(exp):
    try:
        return int(exp)
    except:
        return None

def candidate_key(meta, idx):
    return meta.get("contact") or meta.get("email") or meta.get("name") or f"anonymous_{idx}"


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

    search_kwargs = {}

    if query_role:
        search_kwargs["filter"] = {
            "role": query_role
        }

    # docs = vectordb.similarity_search(
    #     "developer resume",
    #     k=50,
    #     **search_kwargs
    # )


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
    grouped_candidates = defaultdict(list)

    for i, doc in enumerate(docs):
        meta = doc.metadata
        key = candidate_key(meta, i)
        grouped_candidates[key].append(doc)

    all_candidates = []

    for key, person_docs in grouped_candidates.items():
        meta = person_docs[0].metadata

        all_candidates.append({
            "name": meta.get("name"),
            "experience": normalize_experience(meta.get("experience")),
            "role": normalize_role(meta.get("role")),
            "skills": meta.get("skills", []),
            "contact": meta.get("contact"),
            "email": meta.get("email"),
            "content": "\n".join(d.page_content for d in person_docs)
        })
    
    # referenced_candidates = [
    #     c for c in all_candidates
    #     if (not query_role or c["role"] == query_role)
    #     and (
    #         not experience_range
    #         or (
    #             c["experience"] is not None
    #             and experience_range[0] <= c["experience"] <= experience_range[1]
    #         )
    #     )
    # ]

    referenced_candidates = [
        c for c in all_candidates
        if c["role"] == query_role
        and (
            not experience_range
            or (
                c["experience"] is not None
                and experience_range[0] <= c["experience"] <= experience_range[1]
            )
        )
    ]

    # =========================
    # 6️⃣ LLM 분석 (히스토리 포함)
    # =========================
    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0
    )

    resume_contents = "\n\n".join(
        [c["content"] for c in all_candidates]
    )

    skill_text = ", ".join(target_skills) if target_skills else "주요 기술 스택"

    exp_text = (
        f"{experience_range[0]}~{experience_range[1]}년차"
        if experience_range else
        "유사 연차"
    )

    role_text = query_role if query_role else "개발자"

    # =========================
    # 7️⃣ 요청별 프롬프트 설정
    # =========================

    intent_type = intent.get("intent")
    # memory = get_memory(session_id)

    # conversation_summary = build_conversation_summary(memory)

    # context_block = ""
    # if conversation_summary:
    #     context_block = f"""
    # 이전 대화 맥락:
    # {conversation_summary}

    # 위 맥락을 반드시 고려해서 질문에 답해.
    # """ 

    if intent_type == "learning_path":
        prompt = build_learning_path_prompt(
            role=query_role,
            question=question,
            resume_contents=resume_contents,
        )

    elif intent_type == "level_comparison":
        prompt = build_level_comparison_prompt(
            role=query_role,
            question=question,
            resume_contents=resume_contents,
            experience_range=experience_range,
            # context=context_block
        )

    elif intent_type == "career_insight":
        prompt = build_career_insight_prompt(
            role=query_role,
            question=question,
            resume_contents=resume_contents,
            experience_range=experience_range,
        )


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
            "intent": intent_type,
            "experience_group": exp_text,
            "role": role_text,
            "analysis": analysis_result,
        },
        "developers": [
            {
                "name": c["name"],
                "experience": c["experience"],
                "role": c["role"],
                "skills": c["skills"],
                "contact": c["contact"],
                "email": c["email"]
            }
            for c in referenced_candidates
        ],
        "cta": "참고된 개발자들과 커피챗을 진행해볼까요?"
    }
