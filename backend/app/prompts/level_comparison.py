def build_level_comparison_prompt(
    role: str,
    question: str,
    resume_contents: str,
    experience_range: tuple[int, int] | None,
):
    exp_text = (
        f"{experience_range[0]}~{experience_range[1]}년차"
        if experience_range else "해당 연차"
    )

    return f"""
너는 개발자 이력서를 분석하는 전문가야.

[참고 이력서]
{resume_contents}

⚠️ 분석 규칙:
- 위 이력서에 명시된 기술과 경험만 근거로 분석해.
- 일반적인 개발자론이나 추론은 하지 마.
- 분석 대상은 {exp_text} {role} 개발자다.

질문:
{question}

아래를 분석해:
1. 기술 스택 활용 수준
2. 수행 가능한 실무 범위
"""
