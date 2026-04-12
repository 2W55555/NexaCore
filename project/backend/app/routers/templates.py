from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User, PromptTemplate
from app.schemas import (
    TemplateCreate, TemplateUpdate, TemplateResponse,
    TemplatePreviewRequest
)
from app.routers.auth import get_current_user
from app.services.template_service import template_service

router = APIRouter()


@router.get("", response_model=list[TemplateResponse])
def list_templates(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    templates = db.query(PromptTemplate).filter(
        (PromptTemplate.user_id == current_user.id) | (PromptTemplate.is_system == 1),
        PromptTemplate.status == 1
    ).order_by(PromptTemplate.is_default.desc(), PromptTemplate.created_at.desc()).all()
    return templates


@router.post("", response_model=TemplateResponse)
def create_template(
    template_data: TemplateCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    variables = template_service.extract_variables(template_data.template_content)
    new_template = PromptTemplate(
        user_id=current_user.id,
        name=template_data.name,
        description=template_data.description,
        template_content=template_data.template_content,
        variables=variables,
        is_system=0,
        is_default=0,
        status=1
    )
    db.add(new_template)
    db.commit()
    db.refresh(new_template)
    return new_template


@router.get("/{template_id}", response_model=TemplateResponse)
def get_template(
    template_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    template = db.query(PromptTemplate).filter(
        PromptTemplate.id == template_id,
        (PromptTemplate.user_id == current_user.id) | (PromptTemplate.is_system == 1)
    ).first()
    if not template:
        raise HTTPException(status_code=404, detail="模板不存在")
    return template


@router.put("/{template_id}", response_model=TemplateResponse)
def update_template(
    template_id: int,
    update_data: TemplateUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    template = db.query(PromptTemplate).filter(
        PromptTemplate.id == template_id,
        (PromptTemplate.user_id == current_user.id) | (PromptTemplate.is_system == 1)
    ).first()
    if not template:
        raise HTTPException(status_code=404, detail="模板不存在")
    if template.is_system and current_user.role.value != "admin":
        raise HTTPException(status_code=403, detail="无权修改系统内置模板")
    update_dict = update_data.model_dump(exclude_unset=True)
    for field, value in update_dict.items():
        setattr(template, field, value)
    if update_data.template_content:
        template.variables = template_service.extract_variables(update_data.template_content)
    db.commit()
    db.refresh(template)
    return template


@router.delete("/{template_id}")
def delete_template(
    template_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    template = db.query(PromptTemplate).filter(
        PromptTemplate.id == template_id,
        PromptTemplate.user_id == current_user.id
    ).first()
    if not template:
        raise HTTPException(status_code=404, detail="模板不存在或无权删除")
    if template.is_system:
        raise HTTPException(status_code=403, detail="不能删除系统内置模板")
    template.status = 0
    db.commit()
    return {"message": "删除成功"}


@router.post("/{template_id}/preview")
def preview_template(
    request: TemplatePreviewRequest,
    template_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    template = db.query(PromptTemplate).filter(
        PromptTemplate.id == template_id,
        (PromptTemplate.user_id == current_user.id) | (PromptTemplate.is_system == 1)
    ).first()
    if not template:
        raise HTTPException(status_code=404, detail="模板不存在")
    rendered = template_service.render(template.template_content, request.variables)
    return {
        "template_name": template.name,
        "rendered_content": rendered,
        "variables_used": list(request.variables.keys())
    }


@router.post("/{template_id}/set-default")
def set_default_template(
    template_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    template = db.query(PromptTemplate).filter(
        PromptTemplate.id == template_id,
        (PromptTemplate.user_id == current_user.id) | (PromptTemplate.is_system == 1)
    ).first()
    if not template:
        raise HTTPException(status_code=404, detail="模板不存在")
    db.query(PromptTemplate).filter(
        PromptTemplate.user_id == current_user.id
    ).update({"is_default": 0})
    template.is_default = 1
    db.commit()
    return {"message": f"已将「{template.name}」设为默认模板"}
