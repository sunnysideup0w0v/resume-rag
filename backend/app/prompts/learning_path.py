def build_learning_path_prompt(
    role: str,
    question: str,
    resume_contents: str,
):
    return f"""
너는 주니어 개발자의 커리어를 도와주는 멘토야.

질문자는 이제 막 {role} 개발자로 커리어를 시작하려고 해.

[참고 이력서]
아래는 현재 업계에서 활동 중인 {role} 개발자들의 예시다.
정답이 아니라 참고 자료다.

{resume_contents}

⚠️ 작성 규칙:
- 연차는 1~3년차 기준으로 설명해.
- 이력서에 없는 기술도 입문자에게 일반적으로 권장된다면 제안 가능.
- 단, {role} 역할을 벗어나지 마.

질문:
{question}

아래 순서로 답변해:
1. 1~3년차 {role} 개발자의 학습 우선순위
2. 처음 6개월 / 1년 / 3년 로드맵
3. 지금은 몰라도 되는 기술 vs 필수 기술
"""
