import os
import uuid
from fastapi import APIRouter, Depends, HTTPException, Query, Body, File, UploadFile
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import func as sa_func
from datetime import datetime
from typing import Optional

from app.database import get_db
from app.models import User, PolicyInterpretation, PolicyTemplate
from app.schemas import (
    PolicyInterpretationRequest, PolicyInterpretationResponse,
    PolicyTemplateCreate, PolicyTemplateUpdate, PolicyTemplateResponse,
    PolicyListResponse,
)
from app.routers.auth import get_current_user
from app.services.ai_service import ai_service, _translate_error

router = APIRouter(tags=["政策解读"])

DEFAULT_SYSTEM_PROMPT = """你是一位专业的汽车行业政策分析师，擅长解读各类汽车相关政策文件。
你需要对用户提供的政策文档进行深度分析，给出专业、客观的结论和建议。"""

DEFAULT_ANALYSIS_PROMPT = """请分析以下政策文档内容，输出以下结构：
## 政策摘要
（200字以内的核心要点总结）

## 核心结论
（3-5条关键结论，每条附带影响程度：高/中/低）

## 影响维度
从以下维度分析政策影响：
1. 市场准入与合规要求
2. 补贴与激励政策
3. 消费者权益保护
4. 经销商经营规范
5. 技术标准与认证要求

## 关键时间节点
列出政策实施的关键日期"""

DEFAULT_PLAN_PROMPT = """基于以上政策分析结论，为本月制定可执行的行动方案：
## 本月行动计划
（按优先级排列的5-8条具体行动项）

### 重点工作
- 行动1：具体描述 + 负责人建议 + 完成时限
- 行动2：...

### 风险预警
- 风险1：描述 + 应对措施
- 风险2：...

### 预期成果
量化指标（如：预计覆盖X个客户、提升Y%转化率等）"""


@router.get("/templates")
def list_policy_templates(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    templates = db.query(PolicyTemplate).filter(
        (PolicyTemplate.user_id == current_user.id) | (PolicyTemplate.is_system == 1),
        PolicyTemplate.status == 1
    ).order_by(PolicyTemplate.is_default.desc(), PolicyTemplate.created_at.desc()).all()
    return templates


@router.post("/templates")
def create_policy_template(
    data: PolicyTemplateCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    tpl = PolicyTemplate(
        user_id=current_user.id,
        name=data.name,
        description=data.description,
        system_prompt=data.system_prompt,
        analysis_prompt=data.analysis_prompt or "",
        plan_prompt=data.plan_prompt or "",
        variables=data.variables or [],
        is_system=0,
        is_default=0,
    )
    db.add(tpl)
    db.commit()
    db.refresh(tpl)
    return tpl


@router.put("/templates/{tpl_id}")
def update_policy_template(
    tpl_id: int,
    data: PolicyTemplateUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    tpl = db.query(PolicyTemplate).filter(
        PolicyTemplate.id == tpl_id,
        PolicyTemplate.user_id == current_user.id
    ).first()
    if not tpl:
        raise HTTPException(status_code=404, detail="模板不存在")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(tpl, field, value)
    db.commit()
    db.refresh(tpl)
    return tpl


@router.delete("/templates/{tpl_id}")
def delete_policy_template(
    tpl_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    tpl = db.query(PolicyTemplate).filter(
        PolicyTemplate.id == tpl_id,
        PolicyTemplate.user_id == current_user.id
    ).first()
    if not tpl:
        raise HTTPException(status_code=404, detail="模板不存在")
    if tpl.is_system:
        raise HTTPException(status_code=400, detail="系统内置模板不能删除")
    db.delete(tpl)
    db.commit()
    return {"message": "已删除"}


@router.post("/templates/{tpl_id}/set-default")
async def set_default_template(
    tpl_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    tpl = db.query(PolicyTemplate).filter(
        PolicyTemplate.id == tpl_id,
        PolicyTemplate.user_id == current_user.id
    ).first()
    if not tpl:
        raise HTTPException(status_code=404, detail="模板不存在")
    db.query(PolicyTemplate).filter(
        PolicyTemplate.user_id == current_user.id,
        PolicyTemplate.is_system == 0
    ).update({"is_default": 0})
    tpl.is_default = 1
    db.commit()
    return {"message": "已设为默认"}


@router.get("/interpretations", response_model=PolicyListResponse)
def list_interpretations(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    keyword: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(PolicyInterpretation).filter(
        PolicyInterpretation.user_id == current_user.id
    )
    if keyword:
        query = query.filter(PolicyInterpretation.title.contains(keyword))
    total = query.count()
    items = query.order_by(PolicyInterpretation.created_at.desc())\
        .offset((page - 1) * page_size)\
        .limit(page_size)\
        .all()
    return {"total": total, "page": page, "page_size": page_size, "items": items}


@router.get("/interpretations/{interp_id}")
def get_interpretation(
    interp_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    interp = db.query(PolicyInterpretation).filter(
        PolicyInterpretation.id == interp_id,
        PolicyInterpretation.user_id == current_user.id
    ).first()
    if not interp:
        raise HTTPException(status_code=404, detail="记录不存在")
    return interp


@router.delete("/interpretations/{interp_id}")
def delete_interpretation(
    interp_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    interp = db.query(PolicyInterpretation).filter(
        PolicyInterpretation.id == interp_id,
        PolicyInterpretation.user_id == current_user.id
    ).first()
    if not interp:
        raise HTTPException(status_code=404, detail="记录不存在")
    db.delete(interp)
    db.commit()
    return {"message": "已删除"}


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    allowed_extensions = {".txt", ".pdf", ".docx", ".doc"}
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in allowed_extensions:
        raise HTTPException(status_code=400, detail=f"不支持的文件格式: {ext}，支持 {allowed_extensions}")

    raw_content = await file.read()
    text_content = ""

    if ext == ".txt":
        try:
            text_content = raw_content.decode("utf-8")
        except UnicodeDecodeError:
            text_content = raw_content.decode("gbk", errors="ignore")
    elif ext == ".pdf":
        try:
            import PyPDF2
            from io import BytesIO
            reader = PyPDF2.PdfReader(BytesIO(raw_content))
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text_content += page_text + "\n"
        except Exception as e:
            text_content = f"[PDF解析失败: {str(e)}] 原始文件大小: {len(raw_content)} bytes"
    elif ext in (".docx", ".doc"):
        try:
            import docx
            from io import BytesIO
            doc = docx.Document(BytesIO(raw_content))
            text_content = "\n".join([p.text for p in doc.paragraphs])
        except Exception as e:
            text_content = f"[Word文档解析失败: {str(e)}] 原始文件大小: {len(raw_content)} bytes"

    MAX_CONTENT_LENGTH = 50000
    if len(text_content) > MAX_CONTENT_LENGTH:
        text_content = text_content[:MAX_CONTENT_LENGTH] + f"\n\n[文档已截断，原文共 {len(text_content)} 字符]"

    title = os.path.splitext(file.filename)[0]
    interp = PolicyInterpretation(
        user_id=current_user.id,
        title=title,
        original_filename=file.filename,
        document_content=text_content,
        status=0,
    )
    db.add(interp)
    db.commit()
    db.refresh(interp)
    return {
        "id": interp.id,
        "title": title,
        "filename": file.filename,
        "content_length": len(text_content),
        "preview": text_content[:500] + ("..." if len(text_content) > 500 else "")
    }


@router.post("/analyze/{interp_id}")
async def analyze_document(
    interp_id: int,
    data: Optional[PolicyInterpretationRequest] = Body(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    interp = db.query(PolicyInterpretation).filter(
        PolicyInterpretation.id == interp_id,
        PolicyInterpretation.user_id == current_user.id
    ).first()
    if not interp:
        raise HTTPException(status_code=404, detail="记录不存在")
    if not interp.document_content:
        raise HTTPException(status_code=400, detail="文档内容为空")

    system_prompt = DEFAULT_SYSTEM_PROMPT
    analysis_prompt = DEFAULT_ANALYSIS_PROMPT
    plan_prompt = DEFAULT_PLAN_PROMPT
    
    template_id = data.template_id if data else None
    custom_prompts = data.custom_prompts if data and data.custom_prompts else {}
    
    if template_id:
        tpl = db.query(PolicyTemplate).filter(PolicyTemplate.id == template_id).first()
        if tpl:
            system_prompt = tpl.system_prompt
            analysis_prompt = tpl.analysis_prompt or DEFAULT_ANALYSIS_PROMPT
            plan_prompt = tpl.plan_prompt or DEFAULT_PLAN_PROMPT
            tpl.use_count += 1
            db.commit()

    full_text = f"=== 政策文档原文 ===\n{interp.document_content}\n\n"
    if custom_prompts.get("analysis"):
        analysis_prompt = custom_prompts["analysis"]
    if custom_prompts.get("plan"):
        plan_prompt = custom_prompts["plan"]

    import json

    async def generate():
        yield 'data: {"type":"start"}\n\n'

        has_error = False
        summary = ""
        conclusion = ""
        monthly_plan = ""

        yield 'data: {"type":"analysis","prompt":"analyzing..."}\n\n'
        try:
            async for chunk in ai_service.generate_stream(current_user, system_prompt, full_text + "\n\n" + analysis_prompt):
                if chunk == "\n__STREAM_END__":
                    break
                if chunk.startswith('{"error"'):
                    yield 'data: {"type":"error","message":' + json.dumps(_translate_error(chunk), ensure_ascii=False) + '}\n\n'
                    has_error = True
                    break
                summary += chunk
                yield 'data: {"type":"analysis","content":' + json.dumps(chunk, ensure_ascii=False) + '}\n\n'
        except Exception as e:
            yield 'data: {"type":"error","message":' + json.dumps(_translate_error(str(e)), ensure_ascii=False) + '}\n\n'
            has_error = True

        if not has_error and summary:
            yield 'data: {"type":"conclusion","prompt":"generating..."}\n\n'
            conclusion_prompt = f"Based on analysis: {summary[:500]}\n\nPlease extract 3-5 key conclusions with impact level."
            try:
                async for chunk in ai_service.generate_stream(current_user, system_prompt, conclusion_prompt):
                    if chunk == "\n__STREAM_END__":
                        break
                    if chunk.startswith('{"error"'):
                        yield 'data: {"type":"error","message":' + json.dumps(_translate_error(chunk), ensure_ascii=False) + '}\n\n'
                        has_error = True
                        break
                    conclusion += chunk
                    yield 'data: {"type":"conclusion","content":' + json.dumps(chunk, ensure_ascii=False) + '}\n\n'
            except Exception as e:
                yield 'data: {"type":"error","message":' + json.dumps(_translate_error(str(e)), ensure_ascii=False) + '}\n\n'
                has_error = True

        if not has_error and summary and conclusion:
            yield 'data: {"type":"plan","prompt":"planning..."}\n\n'
            plan_full = f"Title: {interp.title}\nSummary: {summary}\nConclusions: {conclusion}\n{plan_prompt}"
            try:
                async for chunk in ai_service.generate_stream(current_user, system_prompt, plan_full):
                    if chunk == "\n__STREAM_END__":
                        break
                    if chunk.startswith('{"error"'):
                        yield 'data: {"type":"error","message":' + json.dumps(_translate_error(chunk), ensure_ascii=False) + '}\n\n'
                        has_error = True
                        break
                    monthly_plan += chunk
                    yield 'data: {"type":"plan","content":' + json.dumps(chunk, ensure_ascii=False) + '}\n\n'
            except Exception as e:
                yield 'data: {"type":"error","message":' + json.dumps(_translate_error(str(e)), ensure_ascii=False) + '}\n\n'
                has_error = True

        if summary or conclusion or monthly_plan:
            interp.summary = summary
            interp.conclusion = conclusion
            interp.monthly_plan = monthly_plan
            interp.template_id = template_id
            interp.status = 1
            db.commit()

        if has_error:
            yield 'data: {"type":"failed"}\n\n'
        else:
            yield 'data: {"type":"done"}\n\n'

    return StreamingResponse(generate(), media_type="text/event-stream")


@router.post("/export/{interp_id}")
def export_pdf(
    interp_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    import urllib.parse
    
    interp = db.query(PolicyInterpretation).filter(
        PolicyInterpretation.id == interp_id,
        PolicyInterpretation.user_id == current_user.id
    ).first()
    if not interp:
        raise HTTPException(status_code=404, detail="记录不存在")
    
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import cm
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
        from reportlab.lib.enums import TA_CENTER, TA_LEFT
        from reportlab.lib.colors import HexColor
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont

        font_path = "C:/Windows/Fonts/msyh.ttc"
        if not os.path.exists(font_path):
            font_path = "C:/Windows/Fonts/simsun.ttc"
        if not os.path.exists(font_path):
            font_path = None

        cn_font = 'CNFont'
        cn_font_bold = 'CNFontBold'
        if font_path:
            try:
                pdfmetrics.registerFont(TTFont(cn_font, font_path, subfontIndex=0))
                pdfmetrics.registerFont(TTFont(cn_font_bold, font_path, subfontIndex=1))
            except Exception:
                cn_font = 'Helvetica'
                cn_font_bold = 'Helvetica-Bold'

        safe_title = interp.title.replace("/", "_").replace("\\", "_")
        filename = f"政策解读_{safe_title}_{datetime.now().strftime('%Y%m%d%H%M%S')}.pdf"

        export_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "exports")
        os.makedirs(export_dir, exist_ok=True)
        filepath = os.path.join(export_dir, f"policy_{uuid.uuid4().hex[:8]}.pdf")

        doc = SimpleDocTemplate(filepath, pagesize=A4,
                               rightMargin=2*cm, leftMargin=2*cm,
                               topMargin=2*cm, bottomMargin=2*cm)
        styles = getSampleStyleSheet()

        title_style = ParagraphStyle('TitleCN', parent=styles['Heading1'],
                                   fontName=cn_font_bold, fontSize=18,
                                   textColor=HexColor('#1a365d'), spaceAfter=12)
        heading_style = ParagraphStyle('HeadingCN', parent=styles['Heading2'],
                                    fontName=cn_font_bold, fontSize=13,
                                    textColor=HexColor('#2c5282'), spaceBefore=16, spaceAfter=6)
        body_style = ParagraphStyle('BodyCN', parent=styles['Normal'],
                                  fontName=cn_font, fontSize=10,
                                  leading=18, spaceAfter=8)

        story = []
        story.append(Paragraph(f"政策分析报告", title_style))
        story.append(Paragraph(f"文件：{interp.original_filename or interp.title}", body_style))
        story.append(Paragraph(f"日期：{interp.created_at.strftime('%Y-%m-%d %H:%M')}", body_style))
        story.append(Spacer(1, 12))

        story.append(Paragraph("一、政策摘要", heading_style))
        for para in (interp.summary or "").split("\n"):
            if para.strip():
                story.append(Paragraph(para.strip(), body_style))
        
        story.append(Spacer(1, 8))
        story.append(Paragraph("二、核心结论", heading_style))
        for para in (interp.conclusion or "").split("\n"):
            if para.strip():
                story.append(Paragraph(para.strip(), body_style))

        story.append(Spacer(1, 8))
        story.append(Paragraph("三、本月行动方案", heading_style))
        for para in (interp.monthly_plan or "").split("\n"):
            if para.strip():
                story.append(Paragraph(para.strip(), body_style))
        
        doc.build(story)
    except ImportError:
        raise HTTPException(status_code=500, detail="PDF generation requires reportlab. Run: pip install reportlab")

    interp.export_count += 1
    db.commit()
    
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
        media_type='application/pdf',
        headers={'Content-Disposition': f"attachment; filename*=UTF-8''{encoded_filename}"}
    )


@router.post("/{interp_id}/favorite")
def toggle_favorite(
    interp_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    interp = db.query(PolicyInterpretation).filter(
        PolicyInterpretation.id == interp_id,
        PolicyInterpretation.user_id == current_user.id
    ).first()
    if not interp:
        raise HTTPException(status_code=404, detail="记录不存在")
    interp.is_favorited = 0 if interp.is_favorited else 1
    db.commit()
    return {"is_favorited": interp.is_favorited}
