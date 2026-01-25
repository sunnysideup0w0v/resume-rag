def base_rules(role: str) -> str:
    return f"""
⚠️ 공통 규칙:
- 분석 대상은 오직 {role} 개발자다.
- 다른 역할(frontend/backend/fullstack/unity)을 언급하지 마.
- 이름, 이메일, 연락처 등 개인 식별 정보는 언급하지 마.
"""
