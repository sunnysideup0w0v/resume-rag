# backend/app/prompts/career_insight.py

def build_career_insight_prompt(
    role: str,
    question: str,
    resume_contents: str,
    experience_range: tuple[int, int] | None,
):
    exp_text = (
        f"{experience_range[0]}~{experience_range[1]}년차"
        if experience_range
        else "해당 연차"
    )

    return f"""
너는 개발자 이력서를 분석해
커리어 인사이트를 도출하는 전문가야.

[참고 이력서]
아래는 실제 {role} 개발자들의 이력서 데이터다.

{resume_contents}

⚠️ 분석 규칙:
- 분석 대상은 {exp_text} {role} 개발자다.
- 위 이력서에서 공통적으로 반복되는 경험과 기술을 중심으로 분석해.
- 이력서에 없는 기술을 새로 제안하지 마.
- 학습 로드맵이나 공부 방법을 제시하지 마.
- 일반적인 개발자론이 아니라, 이 이력서들에서 드러난 특징만 정리해.

질문:
{question}

아래 항목 위주로 작성해:
1. 이 연차 {role} 개발자들의 주요 특징
2. 강점으로 자주 나타나는 역량
3. 커리어 상에서 갈리기 시작하는 포인트
"""
