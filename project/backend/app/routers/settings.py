from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func as sa_func
from datetime import datetime, timedelta

from app.database import get_db
from app.models import User, Brand, Script, CarModel
from app.schemas import AIConfigUpdate, AIConfigItem, AITestRequest, StatsOverview
from app.routers.auth import get_current_user, get_admin_user
from app.services.ai_service import ai_service

router = APIRouter(tags=["系统设置"])


@router.get("/ai-config")
def get_ai_config(current_user: User = Depends(get_current_user)):
    config = current_user.ai_config or []
    return {"config": config}


@router.put("/ai-config")
def update_ai_config(
    data: AIConfigUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    current_user.ai_config = [
        {k: v for k, v in item.model_dump().items() if not k.startswith('_')}
        for item in data.providers
    ]
    db.commit()
    ai_service.clear_cache()
    return {"message": "AI配置已更新"}


@router.post("/ai-test")
async def test_ai_connection(
    request: AITestRequest,
    current_user: User = Depends(get_current_user)
):
    if request.base_url and request.api_key and request.default_model:
        result = await ai_service.test_connection_raw(
            base_url=request.base_url,
            api_key=request.api_key,
            model=request.default_model
        )
    else:
        result = await ai_service.test_connection(current_user)
    return result


@router.get("/stats/overview", response_model=StatsOverview)
def get_stats_overview(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    total_scripts = 0
    today_scripts = 0
    week_scripts = 0
    style_distribution = {}
    top_models = []

    try:
        total_scripts = db.query(sa_func.count(Script.id)).filter(Script.user_id == current_user.id).scalar() or 0
        today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        week_ago = today - timedelta(days=7)
        today_scripts = db.query(sa_func.count(Script.id)).filter(
            Script.user_id == current_user.id,
            Script.created_at >= today
        ).scalar() or 0
        week_scripts = db.query(sa_func.count(Script.id)).filter(
            Script.user_id == current_user.id,
            Script.created_at >= week_ago
        ).scalar() or 0

        style_rows = db.query(Script.style_type, sa_func.count(Script.id).label('cnt')).filter(
            Script.user_id == current_user.id
        ).group_by(Script.style_type).all()
        style_distribution = {row.style_type: row.cnt for row in style_rows}

        model_rows = db.query(
            CarModel.model_name,
            sa_func.count(Script.id).label('cnt')
        ).join(Script, Script.model_id == CarModel.id).filter(
            Script.user_id == current_user.id
        ).group_by(CarModel.id).order_by(sa_func.count(Script.id).desc()).limit(10).all()
        top_models = [{"model_name": row.model_name, "count": row.cnt} for row in model_rows]
    except Exception:
        pass

    total_models = db.query(sa_func.count(CarModel.id)).filter(CarModel.status == 1).scalar() or 0
    total_brands = db.query(sa_func.count(Brand.id)).scalar() or 0

    return StatsOverview(
        total_scripts=total_scripts,
        total_models=total_models,
        total_brands=total_brands,
        today_scripts=today_scripts,
        week_scripts=week_scripts,
        style_distribution=style_distribution,
        top_models=top_models
    )
