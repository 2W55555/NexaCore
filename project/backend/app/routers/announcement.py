from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import Optional

from app.database import get_db
from app.models import User, Announcement, FeishuTask, PolicyInterpretation, Script, SystemSetting
from app.schemas import (
    AnnouncementCreate, AnnouncementUpdate, AnnouncementResponse,
    AnnouncementListResponse,
    FeishuSendRequest, FeishuConfigUpdate, FeishuResponse
)
from app.routers.auth import get_current_user, get_admin_user
import httpx
import json
from datetime import datetime

router = APIRouter(tags=["公告管理"])


def _now_str():
    return datetime.now().strftime("%Y-%m-%d %H:%M")

@router.get("", response_model=AnnouncementListResponse)
def list_announcements(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Announcement).filter(Announcement.is_active == 1)
    total = query.count()
    items = query.order_by(desc(Announcement.is_pinned), desc(Announcement.created_at))\
        .offset((page - 1) * page_size).limit(page_size).all()
    result = []
    for item in items:
        resp = AnnouncementResponse.model_validate(item)
        creator = db.query(User).filter(User.id == item.created_by).first()
        resp.creator_name = creator.username if creator else "系统"
        result.append(resp)
    return AnnouncementListResponse(total=total, items=result)

@router.post("", response_model=AnnouncementResponse)
def create_announcement(
    data: AnnouncementCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user)
):
    ann = Announcement(
        title=data.title,
        content=data.content,
        announcement_type=data.announcement_type,
        priority=data.priority,
        is_pinned=data.is_pinned,
        created_by=current_user.id
    )
    db.add(ann)
    db.commit()
    db.refresh(ann)
    resp = AnnouncementResponse.model_validate(ann)
    resp.creator_name = current_user.username
    return resp

@router.put("/{id}", response_model=AnnouncementResponse)
def update_announcement(
    id: int,
    data: AnnouncementUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user)
):
    ann = db.query(Announcement).filter(Announcement.id == id).first()
    if not ann:
        raise HTTPException(status_code=404, detail="公告不存在")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(ann, key, value)
    db.commit()
    db.refresh(ann)
    resp = AnnouncementResponse.model_validate(ann)
    creator = db.query(User).filter(User.id == ann.created_by).first()
    resp.creator_name = creator.username if creator else "系统"
    return resp

@router.delete("/{id}")
def delete_announcement(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user)
):
    ann = db.query(Announcement).filter(Announcement.id == id).first()
    if not ann:
        raise HTTPException(status_code=404, detail="公告不存在")
    ann.is_active = 0
    db.commit()
    return {"message": "已删除"}


def _feishu_key(user_id: int, app_id: str, suffix: str) -> str:
    return f"feishu_u{user_id}_{app_id}_{suffix}"


def _get_all_user_feishu_configs(db: Session, user_id: int) -> list[dict]:
    rows = db.query(SystemSetting).filter(
        SystemSetting.setting_key.like(f"feishu_u{user_id}_%_app_id")
    ).all()
    configs = []
    for row in rows:
        app_id = row.setting_value
        if not app_id or not app_id.startswith("cli_"):
            continue
        secret_key = _feishu_key(user_id, app_id, "app_secret")
        chat_key = _feishu_key(user_id, app_id, "chat_ids")
        secret_row = db.query(SystemSetting).filter(SystemSetting.setting_key == secret_key).first()
        chat_row = db.query(SystemSetting).filter(SystemSetting.setting_key == chat_key).first()
        chat_ids = []
        if chat_row and chat_row.setting_value:
            try:
                import json as _json
                raw = _json.loads(chat_row.setting_value)
                chat_ids = [c for c in raw if c and c.startswith("oc_")]
            except Exception:
                if chat_row.setting_value and chat_row.setting_value.startswith("oc_"):
                    chat_ids = [chat_row.setting_value]
        configs.append({
            "app_id": app_id,
            "app_secret": secret_row.setting_value if secret_row else "",
            "chat_ids": chat_ids,
            "updated_at": row.updated_at.isoformat() if row.updated_at else None
        })
    return sorted(configs, key=lambda x: x["updated_at"] or "", reverse=True)


def _get_latest_feishu_config(db: Session, user_id: int) -> dict:
    configs = _get_all_user_feishu_configs(db, user_id)
    if configs:
        cfg = configs[0]
        return {
            "app_id": cfg["app_id"],
            "app_secret": cfg["app_secret"],
            "default_chat_id": cfg["chat_ids"][0] if cfg["chat_ids"] else "",
            "chat_ids": cfg["chat_ids"]
        }
    return {"app_id": "", "app_secret": "", "default_chat_id": "", "chat_ids": []}


def _get_feishu_config_by_app_id(db: Session, user_id: int, app_id: str) -> dict:
    secret_key = _feishu_key(user_id, app_id, "app_secret")
    chat_key = _feishu_key(user_id, app_id, "chat_ids")
    secret_row = db.query(SystemSetting).filter(SystemSetting.setting_key == secret_key).first()
    chat_row = db.query(SystemSetting).filter(SystemSetting.setting_key == chat_key).first()
    chat_ids = []
    if chat_row and chat_row.setting_value:
        try:
            import json as _json
            chat_ids = [c for c in _json.loads(chat_row.setting_value) if c and c.startswith("oc_")]
        except Exception:
            pass
    return {
        "app_id": app_id,
        "app_secret": secret_row.setting_value if secret_row else "",
        "default_chat_id": chat_ids[0] if chat_ids else "",
        "chat_ids": chat_ids,
    }


@router.post("/feishu/config", tags=["飞书集成"])
def update_feishu_config(
    data: FeishuConfigUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    uid = current_user.id
    app_id = (data.app_id or "").strip()
    app_secret = (data.app_secret or "").strip()
    new_chat = (data.default_chat_id or "").strip()

    if not app_id or not app_secret:
        raise HTTPException(status_code=400, detail="App ID 和 App Secret 不能为空")

    existing_key = _feishu_key(uid, app_id, "app_id")
    existing_row = db.query(SystemSetting).filter(SystemSetting.setting_key == existing_key).first()
    existing_chat_ids = []
    if existing_row:
        chat_key = _feishu_key(uid, app_id, "chat_ids")
        chat_row = db.query(SystemSetting).filter(SystemSetting.setting_key == chat_key).first()
        if chat_row and chat_row.setting_value:
            try:
                import json as _json
                existing_chat_ids = _json.loads(chat_row.setting_value)
            except Exception:
                existing_chat_ids = [chat_row.setting_value] if chat_row.setting_value else []

    if new_chat and new_chat not in existing_chat_ids:
        existing_chat_ids.append(new_chat)

    import json as _json
    for suffix, value in [("app_id", app_id), ("app_secret", app_secret), ("chat_ids", _json.dumps(existing_chat_ids))]:
        key = _feishu_key(uid, app_id, suffix)
        row = db.query(SystemSetting).filter(SystemSetting.setting_key == key).first()
        if row:
            row.setting_value = value
        else:
            db.add(SystemSetting(setting_key=key, setting_value=value))
    db.commit()

    return {"message": f"飞书配置已保存（当前应用已配置 {len(existing_chat_ids)} 个群聊）"}

async def _get_feishu_token(user_id: int, db: Session, app_id: str = ""):
    if app_id:
        cfg = _get_feishu_config_by_app_id(db, user_id, app_id)
    else:
        cfg = _get_latest_feishu_config(db, user_id)
    if not cfg.get("app_id"):
        raise Exception("请先配置飞书应用凭证")
    url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
    payload = {
        "app_id": cfg["app_id"],
        "app_secret": cfg["app_secret"]
    }
    async with httpx.AsyncClient() as client:
        resp = await client.post(url, json=payload, timeout=10)
        result = resp.json()
        if result.get("code") != 0:
            raise Exception(f"获取飞书Token失败: {result.get('msg')}")
        return result["tenant_access_token"]

async def _send_feishu_message(token: str, chat_id: str, content: dict):
    url = f"https://open.feishu.cn/open-apis/im/v1/messages?receive_id_type=chat_id"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "receive_id": chat_id,
        "msg_type": "interactive",
        "content": json.dumps(content, ensure_ascii=False)
    }
    async with httpx.AsyncClient() as client:
        resp = await client.post(url, headers=headers, json=payload, timeout=15)
        return resp.json()

def _build_policy_card(title: str, summary: str, conclusion: str, plan: str) -> dict:
    elements = [
        {"tag": "markdown", "content": f"**{title}**"},
        {"tag": "hr"},
        {"tag": "markdown", "content": f"### 📋 政策摘要\n{summary[:500]}..."},
        {"tag": "hr"},
        {"tag": "markdown", "content": f"### 💡 核心结论\n{conclusion[:500]}..."},
        {"tag": "hr"},
        {"tag": "markdown", "content": f"### 📅 行动方案\n{plan[:500]}..."}
    ]
    return {"config": {"wide_screen_mode": True}, "header": {"title": {"tag": "plain_text", "content": "📄 政策解读任务下发"}}, "elements": elements}

def _build_script_card(topic: str, style: str, content: str) -> dict:
    lines = content.strip().split('\n') if content else []

    safe_lines = []
    for line in lines[:10]:
        clean = line.replace("|", "").replace("*", "").replace("#", "").replace("`", "").strip()
        if clean and len(clean) > 0:
            safe_line = clean[:150].replace('\n', ' ').replace('\r', '').replace('\t', ' ')
            safe_lines.append(safe_line)

    if not safe_lines:
        safe_lines = ["(脚本内容已生成，请在系统中查看完整版本)"]

    content_md = "\n".join([f"{i+1}. {line}" for i, line in enumerate(safe_lines)])

    if len(lines) > 10:
        content_md += f"\n\n... 共{len(lines)}行，完整内容请查看系统"

    elements = [
        {"tag": "markdown", "content": f"**📋 {topic}**"},
        {"tag": "hr"},
        {
            "tag": "column_set",
            "flex_mode": "none",
            "background_style": "grey",
            "columns": [
                {
                    "tag": "column",
                    "width": "weighted",
                    "weight": 1,
                    "elements": [
                        {"tag": "markdown", "content": f"**风格：**{style}"}
                    ]
                },
                {
                    "tag": "column",
                    "width": "weighted",
                    "weight": 1,
                    "elements": [
                        {"tag": "markdown", "content": f"**时间：**{_now_str()}"}
                    ]
                }
            ]
        },
        {"tag": "hr"},
        {
            "tag": "markdown",
            "content": f"**📝 脚本内容预览**\n\n{content_md}"
        },
        {"tag": "hr"},
        {"tag": "note", "elements": [{"tag": "plain_text", "content": "💡 请在系统中查看完整脚本内容"}]}
    ]

    return {
        "config": {"wide_screen_mode": True},
        "header": {
            "title": {"tag": "plain_text", "content": "🎬 脚本任务下发"},
            "template": "blue"
        },
        "elements": elements
    }

@router.post("/feishu/send", response_model=FeishuResponse, tags=["飞书集成"])
async def send_to_feishu(
    data: FeishuSendRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not _get_latest_feishu_config(db, current_user.id).get("app_id"):
        raise HTTPException(status_code=400, detail="请先在系统设置中配置飞书应用凭证")

    source_title = ""
    card_content = {}

    if data.task_type == "policy":
        record = db.query(PolicyInterpretation).filter(PolicyInterpretation.id == data.source_id).first()
        if not record:
            raise HTTPException(status_code=404, detail="政策解读记录不存在")
        source_title = record.title
        card_content = _build_policy_card(record.title, record.summary or "", record.conclusion or "", record.monthly_plan or "")
    elif data.task_type == "script":
        record = db.query(Script).filter(Script.id == data.source_id).first()
        if not record:
            raise HTTPException(status_code=404, detail="脚本记录不存在")
        source_title = record.topic or f"脚本#{record.id}"
        card_content = _build_script_card(record.topic or "", record.style_type, record.content)
    else:
        raise HTTPException(status_code=400, detail="不支持的任务类型")

    task = FeishuTask(
        task_type=data.task_type,
        source_id=data.source_id,
        source_title=source_title,
        feishu_chat_id=data.chat_id,
        status="sending",
        created_by=current_user.id
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    try:
        uid = current_user.id
        send_app_id = (data.app_id or "").strip()
        ucfg = _get_feishu_config_by_app_id(db, uid, send_app_id) if send_app_id else _get_latest_feishu_config(db, uid)
        token = await _get_feishu_token(uid, db, send_app_id)
        chat_id = data.chat_id or ucfg.get("default_chat_id", "")
        if not chat_id:
            raise Exception("未指定目标群聊")
        result = await _send_feishu_message(token, chat_id, card_content)

        if result.get("code") == 0:
            task.status = "success"
            task.feishu_task_id = result.get("data", {}).get("message_id", "")
            db.commit()
            return FeishuResponse(task_id=task.id, status="success", feishu_task_id=task.feishu_task_id, message="发送成功")
        else:
            task.status = "failed"
            err_msg = result.get("msg", "未知错误")
            err_code = result.get("code", 0)
            if err_code == 99991403 or "out of the chat" in str(err_msg).lower():
                err_msg = "机器人未加入目标群聊，请先将飞书应用添加到该群聊中（群设置 → 群机器人 → 添加机器人）"
            task.error_message = err_msg
            db.commit()
            return FeishuResponse(task_id=task.id, status="failed", message=f"发送失败: {err_msg}")
    except Exception as e:
        task.status = "failed"
        task.error_message = str(e)
        db.commit()
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/feishu/tasks", tags=["飞书集成"])
def list_feishu_tasks(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(FeishuTask)
    total = query.count()
    items = query.order_by(desc(FeishuTask.created_at)).offset((page - 1) * page_size).limit(page_size).all()
    return {
        "total": total,
        "items": [{
            "id": t.id,
            "task_type": t.task_type,
            "source_id": t.source_id,
            "source_title": t.source_title,
            "feishu_task_id": t.feishu_task_id,
            "feishu_chat_id": t.feishu_chat_id,
            "status": t.status,
            "error_message": t.error_message,
            "created_at": t.created_at.isoformat() if t.created_at else None
        } for t in items]
    }

@router.get("/feishu/config", tags=["飞书集成"])
def get_feishu_config(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    all_configs = _get_all_user_feishu_configs(db, current_user.id)
    latest = _get_latest_feishu_config(db, current_user.id)
    apps = []
    for c in all_configs:
        apps.append({
            "app_id": c["app_id"],
            "chat_ids": c["chat_ids"],
        })
    return {
        "apps": apps,
        "app_id": latest["app_id"][:8] + "****" if latest.get("app_id") else "",
        "has_config": bool(latest.get("app_id")),
        "default_chat_id": latest.get("default_chat_id", ""),
        "chat_ids": latest.get("chat_ids", [])
    }


@router.get("/feishu/configs/history", tags=["飞书集成"])
def list_feishu_configs_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    configs = _get_all_user_feishu_configs(db, current_user.id)
    return {
        "total": len(configs),
        "items": [{
            "id": idx,
            "app_id": c["app_id"],
            "app_secret": c["app_secret"] if current_user.role == "admin" else "",
            "default_chat_id": c["chat_ids"][0] if c["chat_ids"] else "",
            "chat_ids": c["chat_ids"],
            "updated_at": c["updated_at"]
        } for idx, c in enumerate(configs)]
    }


@router.post("/feishu/test", tags=["飞书集成"])
async def test_feishu_connection(
    data: FeishuConfigUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    app_id = (data.app_id or "").strip()
    app_secret = (data.app_secret or "").strip()

    if not app_id or not app_secret:
        raise HTTPException(status_code=400, detail="App ID 和 App Secret 不能为空")

    try:
        token = await _get_feishu_token(current_user.id, db, app_id)
        return {
            "success": True,
            "message": "✅ 飞书连接测试成功！Token获取正常，可以发送消息"
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"❌ 连接失败: {str(e)}"
        }


@router.delete("/feishu/config/{app_id}", tags=["飞书集成"])
def delete_feishu_config(
    app_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    uid = current_user.id
    valid_suffixes = ["app_id", "app_secret", "chat_ids"]
    for suffix in valid_suffixes:
        key = _feishu_key(uid, app_id, suffix)
        row = db.query(SystemSetting).filter(SystemSetting.setting_key == key).first()
        if row:
            db.delete(row)
    db.commit()
    return {"message": "已删除该飞书配置"}
