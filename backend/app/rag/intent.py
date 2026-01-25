from langchain_openai import ChatOpenAI
import json
import re

def parse_insight_intent(question: str):
    """
    사용자 질문을 구조화된 intent로 변환
    """

    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0
    )

#     prompt = f"""
# 사용자의 질문을 분석해서 아래 JSON 형식으로 변환하세요.

# JSON 필드 설명:
# - role: frontend | backend | fullstack | unity 중 하나
# - experience_range: [min, max] 형태의 연차 범위 (없으면 null)
# - target_skills: 질문에서 언급되거나 핵심이 되는 기술 스택 리스트
# - intent:
#   - "level_comparison" (수준 비교)
#   - "career_insight" (커리어 인사이트)
#   - "learning_path" (학습 방향)

# ⚠️ 반드시 JSON만 출력하세요. 코드블록 없이.

# 질문:
# {question}
# """

    prompt = f"""
    사용자의 질문을 분석해서 아래 JSON 형식으로 변환하세요.

    JSON 필드 설명:
    - role:
    - 사용자가 "나는 ~ 개발자가 되고 싶다", "~ 개발자로서" 처럼
        명시적으로 언급한 경우에만 설정하세요.
    - 그렇지 않으면 반드시 null로 설정하세요.
    - 절대로 추론하지 마세요.
    - 허용 값: frontend | backend | fullstack | unity

    - experience_range:
    - [min, max] 형태의 연차 범위
    - 언급되지 않았다면 null

    - target_skills:
    - 질문에서 직접 언급된 기술만 포함하세요.
    - 추론하지 마세요.

    - intent:
    - "level_comparison"
    - "career_insight"
    - "learning_path"

    ⚠️ 반드시 JSON만 출력하세요. 코드블록 없이.

    질문:
    {question}
    """

    response = llm.invoke(prompt).content.strip()

    # 혹시 ```json``` 같은 게 섞여 나오면 제거
    response = re.sub(r"```json|```", "", response).strip()

    try:
        return json.loads(response)
    except Exception as e:
        print("Intent parsing failed:", response)
        return {
            "role": None,
            "experience_range": None,
            "target_skills": [],
            "intent": None
        }
