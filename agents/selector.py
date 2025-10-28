"""
MemeSelector Agent
사용자 힌트를 기반으로 적절한 밈 템플릿을 선택합니다.
"""
from typing import Dict, Optional, List
import os
from pathlib import Path

# 실제 파일명 기반 템플릿 매핑
# data/templates/ 폴더의 실제 파일명을 사용
BASIC_TEMPLATES: Dict[str, str] = {
    "surprise": "오렌지주스줄줄",
    "ending": "여기까집니다",
    "serious": "각박한세상",
    "happy": "방긋",
    "fighting": "파이팅",
    "cute": "귀여운척",
    "tired": "피곤",
    "wink": "윙크",
}

# 키워드 기반 확장 매핑
KEYWORD_MAPPING: Dict[str, str] = {
    # 재미있는
    "놀람": "오렌지주스줄줄",
    "충격": "오렌지주스줄줄",
    "깜짝": "오렌지주스줄줄",
    "놀랐": "오렌지주스줄줄",
    "놀랐어": "오렌지주스줄줄",
    "놀랐다": "오렌지주스줄줄",
    "놀랐어요": "오렌지주스줄줄",
    "놀랐어요": "오렌지주스줄줄",
    
    # 종료/마무리
    "종료": "여기까집니다",
    "끝": "여기까집니다",
    "마무리": "여기까집니다",
    "오늘은": "여기까집니다",
    
    # 진지한/각박한
    "진지": "각박한세상",
    "심각": "각박한세상",
    "각박": "각박한세상",
    "현실": "각박한세상",
    
    
    # 행복/기쁨
    "행복": "방긋",
    "기쁨": "방긋",
    "웃음": "방긋",
    "방긋": "방긋",
    
    # 슬픔/우울
    "안타까": "지쳤나요",
    
    # 피곤
    "피곤": "피곤",
    "지침": "피곤",
    "힘들": "피곤",
    
    # 응원/격려
    "파이팅": "파이팅",
    "응원": "파이팅",
    "격려": "파이팅",
    "힘내": "파이팅",
    
    # 귀여움
    "귀여": "귀여운척",
    "귀엽": "귀여운척",
    
    # 윙크
    "윙크": "윙크",
    "눈": "윙크",
}


def select_template(hint: str) -> str:
    """
    사용자 힌트를 기반으로 적절한 밈 템플릿 ID를 선택합니다.
    
    Args:
        hint: 사용자가 원하는 밈의 분위기나 키워드
        
    Returns:
        str: 선택된 템플릿 ID
    """
    if not hint or hint.strip() == "":
        return "방긋"  # 기본값
    
    hint_lower = hint.lower().strip()
    
    # 1. 직접 매칭 (영어 키워드)
    if hint_lower in BASIC_TEMPLATES:
        return BASIC_TEMPLATES[hint_lower]
    
    # 2. 키워드 부분 매칭
    for keyword, template_id in KEYWORD_MAPPING.items():
        if keyword in hint_lower:
            return template_id
    
    # 3. 영어 키워드 부분 매칭
    for keyword, template_id in BASIC_TEMPLATES.items():
        if keyword in hint_lower:
            return template_id
    
    # 4. 사용 가능한 실제 템플릿 파일명(스템)과의 매칭 시도
    available_ids = _list_available_template_ids()
    if available_ids:
        # 파일 스템과 자연어 간 단순 부분문자열 매칭
        for tid in available_ids:
            tl = tid.lower()
            if tl in hint_lower or hint_lower in tl:
                return tid
        # 시작/끝 일치 등의 느슨한 매칭
        for tid in available_ids:
            tl = tid.lower()
            if tl.startswith(hint_lower) or tl.endswith(hint_lower):
                return tid
    
    # 5. (옵션) LLM 기반 자연어 매핑 시도 (가능하면 실제 파일 목록 중에서 선택)
    if _should_use_llm():
        llm_choice = _llm_select_template(hint, allowed_ids=available_ids or None)
        if llm_choice:
            return llm_choice
    
    # 6. 기본값 반환
    return "방긋"


def _should_use_llm() -> bool:
    """
    환경 변수 설정과 API Key 유무에 따라 LLM 사용 여부를 결정합니다.
    - USE_LLM_SELECTOR=false/0/no 로 설정하면 LLM 사용 안 함
    - OPENAI_API_KEY 없으면 LLM 사용 안 함 (기본값: false)
    """
    use_flag = os.getenv("USE_LLM_SELECTOR", "false").lower() in ("1", "true", "yes")
    has_key = bool(os.getenv("OPENAI_API_KEY"))
    return use_flag and has_key


def _llm_select_template(hint: str, allowed_ids: Optional[List[str]] = None) -> Optional[str]:
    """
    OpenAI 기반 LLM을 사용해 자연어 힌트를 사전 정의된 템플릿 ID 중 하나로 매핑합니다.
    실패 시 None 반환.
    """
    try:
        # 허용 가능한 템플릿 ID 목록 (실제 파일명 사용)
        allowed = allowed_ids if allowed_ids else list({
            "오렌지주스줄줄",
            "여기까집니다",
            "각박한세상",
            "방긋",
            "지쳤나요",
            "파이팅",
            "귀여운척",
            "피곤",
            "윙크",
        })
        from langchain_openai import ChatOpenAI
        model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        llm = ChatOpenAI(model=model, temperature=0)
        prompt = (
            "You map the user's description of a meme mood to exactly one template id from the list.\n"
            f"Allowed template ids: {', '.join(allowed)}\n"
            "Return ONLY the template id with no extra words. If unsure, choose the closest.\n"
            f"User: {hint}\n"
        )
        resp = llm.invoke(prompt)
        text = (resp.content or "").strip().lower().replace("`", "").replace("\n", " ")
        # 정합성 체크
        for aid in allowed:
            if text == aid:
                return aid
        # 응답 문장 안에 포함된 경우 보정
        for aid in allowed:
            if aid in text:
                return aid
        return None
    except Exception:
        return None


def _list_available_template_ids() -> List[str]:
    """
    data/templates 디렉토리에서 사용 가능한 템플릿 파일의 스템 목록을 반환합니다.
    """
    template_dir = Path(__file__).parent.parent / "data" / "templates"
    if not template_dir.exists():
        return []
    ids: List[str] = []
    for p in template_dir.iterdir():
        if p.is_file() and p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}:
            ids.append(p.stem)
    return ids


def get_available_hints() -> Dict[str, str]:
    """
    사용 가능한 힌트와 해당 템플릿 ID를 반환합니다.
    
    Returns:
        Dict[str, str]: 힌트 -> 템플릿 ID 매핑
    """
    return BASIC_TEMPLATES.copy()


def get_template_description(template_id: str) -> str:
    """
    템플릿 ID에 대한 설명을 반환합니다.
    
    Args:
        template_id: 템플릿 ID
        
    Returns:
        str: 템플릿 설명
    """
    descriptions = {
        "오렌지주스줄줄": "재미있는 밈 - 유머/웃음",
        "여기까집니다": "여기까지입니다 - 마무리/종료",
        "각박한세상": "각박한 세상 - 현실/진지함",
        "방긋": "방긋 웃음 - 행복/기쁨",
        "지쳤나요": "지쳤나요 - 피곤/슬픔",
        "파이팅": "파이팅 - 응원/격려",
        "귀여운척": "귀여운 체력 - 귀여움",
        "피곤": "피곤 - 피로/힘듦",
        "윙크": "윙크 - 깜찍함",
    }
    return descriptions.get(template_id, "밈 템플릿")

