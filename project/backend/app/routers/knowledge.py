from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User, Brand, CarModel, CarSellingPoint, Promotion
from app.schemas import (
    BrandCreate, BrandResponse,
    CarModelCreate, CarModelResponse, PaginatedCarModelResponse,
    SellingPointCreate, SellingPointResponse,
    PromotionCreate, PromotionResponse
)
from app.routers.auth import get_current_user, get_admin_user

router = APIRouter()


@router.get("/brands", response_model=list[BrandResponse])
def list_brands(db: Session = Depends(get_db)):
    return db.query(Brand).filter(Brand.status == 1).order_by(Brand.sort_order).all()


@router.post("/brands", response_model=BrandResponse)
def create_brand(
    brand_data: BrandCreate,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    new_brand = Brand(**brand_data.model_dump())
    db.add(new_brand)
    db.commit()
    db.refresh(new_brand)
    return new_brand


@router.get("/models", response_model=PaginatedCarModelResponse)
def list_models(
    brand_id: int = Query(None),
    keyword: str = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    query = db.query(CarModel).filter(CarModel.status == 1)
    if brand_id:
        query = query.filter(CarModel.brand_id == brand_id)
    if keyword:
        query = query.filter(CarModel.model_name.contains(keyword))
    total = query.count()
    items = query.order_by(CarModel.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return {"total": total, "page": page, "page_size": page_size, "items": items}


@router.post("/models", response_model=CarModelResponse)
def create_model(
    model_data: CarModelCreate,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    brand = db.query(Brand).filter(Brand.id == model_data.brand_id).first()
    if not brand:
        raise HTTPException(status_code=404, detail="品牌不存在")
    new_model = CarModel(**model_data.model_dump())
    db.add(new_model)
    db.commit()
    db.refresh(new_model)
    return new_model


@router.put("/models/{model_id}", response_model=CarModelResponse)
def update_model(
    model_id: int,
    model_data: CarModelCreate,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    car_model = db.query(CarModel).filter(CarModel.id == model_id).first()
    if not car_model:
        raise HTTPException(status_code=404, detail="车型不存在")
    for field, value in model_data.model_dump().items():
        setattr(car_model, field, value)
    db.commit()
    db.refresh(car_model)
    return car_model


@router.delete("/models/{model_id}")
def delete_model(model_id: int, current_user: User = Depends(get_admin_user), db: Session = Depends(get_db)):
    car_model = db.query(CarModel).filter(CarModel.id == model_id).first()
    if not car_model:
        raise HTTPException(status_code=404, detail="车型不存在")
    car_model.status = 0
    db.commit()
    return {"message": "删除成功"}


@router.get("/models/{model_id}/selling-points", response_model=list[SellingPointResponse])
def get_selling_points(model_id: int, db: Session = Depends(get_db)):
    return db.query(CarSellingPoint).filter(
        CarSellingPoint.model_id == model_id,
        CarSellingPoint.status == 1
    ).order_by(CarSellingPoint.sort_order).all()


@router.post("/selling-points", response_model=SellingPointResponse)
def create_selling_point(
    sp_data: SellingPointCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    car_model = db.query(CarModel).filter(CarModel.id == sp_data.model_id).first()
    if not car_model:
        raise HTTPException(status_code=404, detail="车型不存在")
    new_sp = CarSellingPoint(**sp_data.model_dump())
    db.add(new_sp)
    db.commit()
    db.refresh(new_sp)
    return new_sp


@router.delete("/selling-points/{sp_id}")
def delete_selling_point(sp_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    sp = db.query(CarSellingPoint).filter(CarSellingPoint.id == sp_id).first()
    if not sp:
        raise HTTPException(status_code=404, detail="卖点不存在")
    sp.status = 0
    db.commit()
    return {"message": "删除成功"}


@router.get("/models/{model_id}/promotions", response_model=list[PromotionResponse])
def get_promotions(model_id: int, active_only: bool = True, db: Session = Depends(get_db)):
    from datetime import datetime as dt
    query = db.query(Promotion).filter(Promotion.model_id == model_id)
    if active_only:
        now = dt.now()
        query = query.filter(
            Promotion.is_active == 1,
            (Promotion.valid_from.is_(None)) | (Promotion.valid_from <= now),
            (Promotion.valid_to.is_(None)) | (Promotion.valid_to >= now)
        )
    return query.order_by(Promotion.created_at.desc()).all()


@router.post("/promotions", response_model=PromotionResponse)
def create_promotion(
    promo_data: PromotionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    car_model = db.query(CarModel).filter(CarModel.id == promo_data.model_id).first()
    if not car_model:
        raise HTTPException(status_code=404, detail="车型不存在")
    new_promo = Promotion(**promo_data.model_dump())
    db.add(new_promo)
    db.commit()
    db.refresh(new_promo)
    return new_promo


@router.delete("/promotions/{promo_id}")
def delete_promotion(promo_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    promo = db.query(Promotion).filter(Promotion.id == promo_id).first()
    if not promo:
        raise HTTPException(status_code=404, detail="优惠信息不存在")
    promo.is_active = 0
    db.commit()
    return {"message": "删除成功"}
