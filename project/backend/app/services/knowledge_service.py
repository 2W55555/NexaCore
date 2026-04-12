from typing import List, Dict
from datetime import datetime
from sqlalchemy.orm import Session
from app.models import CarModel, CarSellingPoint, Promotion, Brand


class KnowledgeService:
    @staticmethod
    def get_brands(db: Session, status: int = 1) -> List[Brand]:
        return db.query(Brand).filter(Brand.status == status).order_by(Brand.sort_order).all()

    @staticmethod
    def get_models(db: Session, brand_id: int = None, keyword: str = None,
                   page: int = 1, page_size: int = 20):
        query = db.query(CarModel).filter(CarModel.status == 1)
        if brand_id:
            query = query.filter(CarModel.brand_id == brand_id)
        if keyword:
            query = query.filter(CarModel.model_name.contains(keyword))
        total = query.count()
        items = query.order_by(CarModel.created_at.desc()).offset(
            (page - 1) * page_size).limit(page_size).all()
        return {"total": total, "items": items}

    @staticmethod
    def get_selling_points(db: Session, model_id: int) -> List[CarSellingPoint]:
        return db.query(CarSellingPoint).filter(
            CarSellingPoint.model_id == model_id,
            CarSellingPoint.status == 1
        ).order_by(CarSellingPoint.sort_order).all()

    @staticmethod
    def get_promotions(db: Session, model_id: int, active_only: bool = True) -> List[Promotion]:
        query = db.query(Promotion).filter(Promotion.model_id == model_id)
        if active_only:
            now = datetime.now()
            query = query.filter(
                Promotion.is_active == 1,
                (Promotion.valid_from.is_(None)) | (Promotion.valid_from <= now),
                (Promotion.valid_to.is_(None)) | (Promotion.valid_to >= now)
            )
        return query.order_by(Promotion.created_at.desc()).all()

    @staticmethod
    def build_knowledge_context(db: Session, model_id: int, include_price: bool = True,
                                include_promotions: bool = True) -> str:
        car_model = db.query(CarModel).filter(CarModel.id == model_id).first()
        if not car_model:
            return ""
        context_parts = []
        context_parts.append(f"【车型信息】{car_model.model_name}")
        if include_price and car_model.price_min and car_model.price_max:
            context_parts.append(f"指导价格：{car_model.price_min}-{car_model.price_max}万元")
        selling_points = KnowledgeService.get_selling_points(db, model_id)
        if selling_points:
            sp_text = "\n".join([f"- [{sp.category}] {sp.title}：{sp.content}" for sp in selling_points])
            context_parts.append(f"\n【核心卖点】\n{sp_text}")
        if include_promotions:
            promotions = KnowledgeService.get_promotions(db, model_id, active_only=True)
            if promotions:
                promo_text = "\n".join([f"- [{p.promo_type.value}] {p.title}：{p.content}" for p in promotions])
                context_parts.append(f"\n【当前优惠】\n{promo_text}")
        return "\n".join(context_parts)


knowledge_service = KnowledgeService()
