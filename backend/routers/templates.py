"""
Templates Router
밈 템플릿 조회 API를 제공합니다.
"""
from fastapi import APIRouter, HTTPException
from pathlib import Path
from typing import List, Dict
from pydantic import BaseModel

router = APIRouter()

# 템플릿 디렉토리
TEMPLATE_DIR = Path("data/templates")


class TemplateInfo(BaseModel):
    """템플릿 정보 모델"""
    id: str
    name: str
    description: str
    path: str
    exists: bool


@router.get("/", response_model=List[TemplateInfo])
async def list_templates():
    """
    사용 가능한 모든 밈 템플릿 목록을 반환합니다.
    
    Returns:
        List[TemplateInfo]: 템플릿 정보 리스트
    """
    from agents.pipeline import get_available_templates
    
    templates = get_available_templates()
    
    # TemplateInfo 형식으로 변환
    result = []
    for tpl in templates:
        result.append(TemplateInfo(
            id=tpl['id'],
            name=tpl['name'],
            description=tpl['description'],
            path=tpl['path'],
            exists=Path(tpl['path']).exists()
        ))
    
    return result


@router.get("/{template_id}", response_model=TemplateInfo)
async def get_template(template_id: str):
    """
    특정 템플릿의 정보를 반환합니다.
    
    Args:
        template_id: 템플릿 ID
        
    Returns:
        TemplateInfo: 템플릿 정보
    """
    from agents.pipeline import get_available_templates
    from agents.selector import get_template_description
    
    templates = get_available_templates()
    
    # 템플릿 찾기
    for tpl in templates:
        if tpl['id'] == template_id:
            return TemplateInfo(
                id=tpl['id'],
                name=tpl['name'],
                description=tpl['description'],
                path=tpl['path'],
                exists=Path(tpl['path']).exists()
            )
    
    raise HTTPException(status_code=404, detail=f"Template not found: {template_id}")


@router.get("/hints/available")
async def get_available_hints():
    """
    사용 가능한 힌트 키워드와 매칭되는 템플릿을 반환합니다.
    
    Returns:
        Dict: 힌트 -> 템플릿 ID 매핑
    """
    from agents.selector import get_available_hints
    
    return {
        "hints": get_available_hints(),
        "description": "Use these hints in the 'user_hint' parameter for automatic template selection"
    }

