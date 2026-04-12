import json
import time
from fastapi import APIRouter, Depends, HTTPException, Query, Body
from fastapi.responses import StreamingResponse, FileResponse
from fastapi.responses import Response
from sqlalchemy.orm import Session
from sqlalchemy import desc, func

from app.database import get_db
from app.models import User, Script, CarModel, PromptTemplate, ScriptExport
from app.schemas import (
    ScriptGenerateRequest, ScriptResponse, ScriptListResponse,
    ScriptUpdate, DuplicateCheckRequest, DuplicateCheckResponse,
    ScriptExportRequest, PaginatedParams
)
from app.routers.auth import get_current_user
from app.services.ai_service import ai_service, _translate_error
from app.services.template_service import template_service
from app.services.dedup_service import dedup_service
from app.services.knowledge_service import knowledge_service
from app.services.export_service import export_service

router = APIRouter()


@router.post("/generate")
async def generate_script(
    request: ScriptGenerateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    car_model = db.query(CarModel).filter(CarModel.id == request.model_id).first()
    if not car_model:
        raise HTTPException(status_code=404, detail="车型不存在")

    template_obj = None
    if request.template_id:
        template_obj = db.query(PromptTemplate).filter(
            PromptTemplate.id == request.template_id,
            (PromptTemplate.user_id == current_user.id) | (PromptTemplate.is_system == 1)
        ).first()
        if not template_obj:
            raise HTTPException(status_code=404, detail="模板不存在或无权访问")
        template_content = template_obj.template_content
    else:
        template_content = template_service.DEFAULT_TEMPLATE

    variables = dict(request.variables)
    if "brand" not in variables or not variables["brand"]:
        variables["brand"] = car_model.brand.name if car_model.brand else ""
    if "brand_en" not in variables or not variables["brand_en"]:
        variables["brand_en"] = car_model.brand.name_en or ""

    system_prompt = template_service.render(template_content, variables)

    knowledge_context = knowledge_service.build_knowledge_context(
        db,
        request.model_id,
        include_price=request.options.get("include_price", True),
        include_promotions=request.options.get("include_promotions", True)
    )

    user_input_parts = [f"请为【{car_model.model_name}】生成一个{request.style_type}风格的短视频口播脚本。"]
    if request.topic:
        user_input_parts.append(f"主题/灵感点：{request.topic}")
    if knowledge_context:
        user_input_parts.append(f"\n\n--- 以下是需要参考的车型信息 ---\n{knowledge_context}")
    user_prompt = "\n".join(user_input_parts)

    async def event_generator():
        full_content = ""
        start_time = time.time()
        yield f"data: {json.dumps({'event': 'start', 'data': {'status': 'generating'}})}\n\n"
        try:
            async for chunk in ai_service.generate_stream(current_user, system_prompt, user_prompt):
                if chunk == "\n__STREAM_END__":
                    break
                if chunk.startswith('{"error"'):
                    yield f"data: {json.dumps({'event': 'error', 'data': {'message': _translate_error(chunk)}})}\n\n"
                    return
                full_content += chunk
                yield f"data: {json.dumps({'event': 'chunk', 'data': {'content': chunk}})}\n\n"

            content_hash = dedup_service.compute_content_hash(full_content)

            existing = db.query(Script).filter(Script.content_hash == content_hash).first()
            if existing:
                yield f"data: {json.dumps({'event': 'warning', 'data': {'type': 'duplicate', 'script_id': existing.id}})}\n\n"

            historical = db.query(Script.content).filter(
                Script.user_id == current_user.id,
                Script.model_id == request.model_id,
                Script.id != 0
            ).limit(50).all()
            historical_texts = [s.content for s in historical]
            similarity_result = dedup_service.compute_similarity(full_content, historical_texts)

            duration_ms = int((time.time() - start_time) * 1000)
            ai_config = (current_user.ai_config or [{}])[0]

            new_script = Script(
                user_id=current_user.id,
                model_id=request.model_id,
                template_id=template_obj.id if template_obj else None,
                style_type=request.style_type,
                topic=request.topic,
                content=full_content,
                content_hash=content_hash,
                similarity_score=similarity_result["max_similarity"],
                ai_provider=ai_config.get("provider"),
                ai_model=ai_config.get("default_model"),
                generation_duration=duration_ms
            )
            db.add(new_script)
            db.commit()
            db.refresh(new_script)

            if template_obj:
                template_obj.use_count += 1
                db.commit()

            done_data = {
                "script_id": new_script.id,
                "duration_ms": duration_ms,
                "similarity_score": similarity_result["max_similarity"],
                "is_duplicate": similarity_result["is_duplicate"]
            }
            yield f"data: {json.dumps({'event': 'done', 'data': done_data})}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'event': 'error', 'data': {'message': _translate_error(str(e))}})}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@router.get("", response_model=ScriptListResponse)
def list_scripts(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    keyword: str = Query(None),
    style_type: str = Query(None),
    model_id: int = Query(None),
    is_favorited: int = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(Script).filter(Script.user_id == current_user.id)
    if keyword:
        query = query.filter(Script.topic.contains(keyword) | Script.content.contains(keyword))
    if style_type:
        query = query.filter(Script.style_type == style_type)
    if model_id:
        query = query.filter(Script.model_id == model_id)
    if is_favorited is not None:
        query = query.filter(Script.is_favorited == is_favorited)
    total = query.count()
    items = query.order_by(desc(Script.created_at)).offset((page - 1) * page_size).limit(page_size).all()

    for script in items:
        if script.similarity_score is None or float(script.similarity_score) == 0.0:
            try:
                historical = db.query(Script.content).filter(
                    Script.user_id == current_user.id,
                    Script.id != script.id
                ).limit(50).all()
                if historical:
                    historical_texts = [s.content for s in historical if s.content]
                    result = dedup_service.compute_similarity(script.content or "", historical_texts)
                    score = result.get("max_similarity", 0.0)
                    script.similarity_score = score
                    db.commit()
                else:
                    print(f"[DEDUP] 脚本{script.id}无历史脚本可对比，跳过")
            except Exception as e:
                print(f"[WARN] 计算脚本{script.id}相似度失败: {e}")
                import traceback
                traceback.print_exc()
                script.similarity_score = 0.0

    return ScriptListResponse(total=total, page=page, page_size=page_size, items=items)


@router.get("/{script_id}", response_model=ScriptResponse)
def get_script(script_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    script = db.query(Script).filter(
        Script.id == script_id,
        Script.user_id == current_user.id
    ).first()
    if not script:
        raise HTTPException(status_code=404, detail="脚本不存在")
    return script


@router.put("/{script_id}", response_model=ScriptResponse)
def update_script(
    script_id: int,
    update_data: ScriptUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    script = db.query(Script).filter(
        Script.id == script_id,
        Script.user_id == current_user.id
    ).first()
    if not script:
        raise HTTPException(status_code=404, detail="脚本不存在")
    update_dict = update_data.model_dump(exclude_unset=True)
    for field, value in update_dict.items():
        setattr(script, field, value)
    if update_data.content:
        script.content_hash = dedup_service.compute_content_hash(update_data.content)
    db.commit()
    db.refresh(script)
    return script


@router.delete("/{script_id}")
def delete_script(script_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    script = db.query(Script).filter(
        Script.id == script_id,
        Script.user_id == current_user.id
    ).first()
    if not script:
        raise HTTPException(status_code=404, detail="脚本不存在")
    db.query(ScriptExport).filter(ScriptExport.script_id == script_id).delete()
    db.delete(script)
    db.commit()
    return {"message": "删除成功"}


@router.post("/{script_id}/favorite")
def toggle_favorite(script_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    script = db.query(Script).filter(
        Script.id == script_id,
        Script.user_id == current_user.id
    ).first()
    if not script:
        raise HTTPException(status_code=404, detail="脚本不存在")
    script.is_favorited = 0 if script.is_favorited else 1
    db.commit()
    return {"is_favorited": script.is_favorited}


@router.post("/check-duplicate", response_model=DuplicateCheckResponse)
def check_duplicate(request: DuplicateCheckRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    historical = db.query(Script.content).filter(
        Script.user_id == current_user.id,
        Script.model_id == request.model_id
    ).all()
    historical_texts = [s.content for s in historical]
    result = dedup_service.compute_similarity(request.content_text, historical_texts)
    suggestion = "内容原创度较高，可以正常生成"
    if result["is_duplicate"]:
        suggestion = "内容与已有脚本高度相似，建议调整主题或风格后重新生成"
    elif result["max_similarity"] > 0.7:
        suggestion = "内容与部分历史脚本存在一定相似性，建议增加差异化元素"
    return DuplicateCheckResponse(
        is_duplicate=result["is_duplicate"],
        similarity_score=result["max_similarity"],
        most_similar_script=result["similar_scripts"][0] if result["similar_scripts"] else None,
        suggestion=suggestion
    )


import urllib.parse

@router.post("/export")
def export_single(script_ids: list = Body(...), current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    scripts = []
    for sid in script_ids:
        script = db.query(Script).filter(
            Script.id == sid,
            Script.user_id == current_user.id
        ).first()
        if script:
            scripts.append(script)
    if not scripts:
        raise HTTPException(status_code=404, detail="未找到可导出的脚本")
    result = export_service.export_batch_scripts(scripts, current_user.id, db)
    filepath = result["filepath"]
    filename = result["filename"]
    encoded_filename = urllib.parse.quote(filename, safe='')
    def iterfile():
        with open(filepath, 'rb') as f:
            while True:
                chunk = f.read(8192)
                if not chunk:
                    break
                yield chunk
    return StreamingResponse(
        iterfile(),
        media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        headers={
            'Content-Disposition': f"attachment; filename*=UTF-8''{encoded_filename}"
        }
    )
