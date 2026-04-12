import bcrypt
import os
import uuid
from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from jose import jwt, JWTError
from datetime import datetime, timedelta

from app.database import get_db
from app.models import User, UserRole
from app.schemas import UserCreate, UserLogin, UserResponse, TokenResponse, TrialUserCreate, TrialUserResponse, TrialUserListResponse, UpdateProfileRequest, ChangePasswordRequest
from app.config import settings

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "uploads", "avatars")
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp"}
MAX_FILE_SIZE = 2 * 1024 * 1024


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain_password: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain_password.encode("utf-8"), hashed.encode("utf-8"))


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="无效的认证凭据",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        user_id: int = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise credentials_exception
    return user


def get_admin_user(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != UserRole.admin:
        raise HTTPException(status_code=403, detail="需要管理员权限")
    return current_user


@router.post("/register", response_model=UserResponse)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.username == user_data.username).first()
    if existing:
        raise HTTPException(status_code=400, detail="用户名已存在")
    hashed_pwd = hash_password(user_data.password)
    new_user = User(username=user_data.username, password_hash=hashed_pwd, role=UserRole.user)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@router.post("/login", response_model=TokenResponse)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    if user.status != 1:
        raise HTTPException(status_code=403, detail="账号已被禁用")
    if user.is_trial and user.expire_at:
        if datetime.now() > user.expire_at:
            raise HTTPException(
                status_code=403,
                detail=f"体验账号已过期（过期时间：{user.expire_at.strftime('%Y-%m-%d %H:%M')}），请联系管理员续期"
            )
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    token_data = {"sub": str(user.id), "username": user.username, "role": user.role.value}
    access_token = jwt.encode(token_data, settings.SECRET_KEY, algorithm="HS256")
    return TokenResponse(access_token=access_token, user=UserResponse.model_validate(user))


@router.get("/profile", response_model=UserResponse)
def get_profile(current_user: User = Depends(get_current_user)):
    return current_user


@router.put("/profile", response_model=UserResponse)
def update_profile(
    data: UpdateProfileRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if data.username and data.username != current_user.username:
        existing = db.query(User).filter(User.username == data.username, User.id != current_user.id).first()
        if existing:
            raise HTTPException(status_code=400, detail="该昵称已被使用")
        current_user.username = data.username
    db.commit()
    db.refresh(current_user)
    return current_user


@router.put("/change-password")
def change_password(
    data: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not verify_password(data.old_password, current_user.password_hash):
        raise HTTPException(status_code=400, detail="当前密码错误")
    current_user.password_hash = hash_password(data.new_password)
    db.commit()
    return {"message": "密码修改成功，请重新登录"}


@router.post("/avatar")
async def upload_avatar(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="请选择文件")
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="仅支持 jpg/png/gif/webp 格式")
    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="文件大小不能超过 2MB")
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    filename = f"{current_user.id}_{uuid.uuid4().hex[:8]}{ext}"
    filepath = os.path.join(UPLOAD_DIR, filename)
    with open(filepath, "wb") as f:
        f.write(content)
    old_avatar = current_user.avatar
    current_user.avatar = f"/uploads/avatars/{filename}"
    db.commit()
    db.refresh(current_user)
    if old_avatar and old_avatar.startswith("/uploads/avatars/"):
        old_path = os.path.join(os.path.dirname(UPLOAD_DIR), old_avatar.lstrip("/"))
        if os.path.exists(old_path):
            os.remove(old_path)
    return {"message": "头像上传成功", "avatar_url": current_user.avatar}


@router.delete("/avatar")
def delete_avatar(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.avatar and current_user.avatar.startswith("/uploads/avatars/"):
        old_path = os.path.join(os.path.dirname(UPLOAD_DIR), current_user.avatar.lstrip("/"))
        if os.path.exists(old_path):
            os.remove(old_path)
    current_user.avatar = None
    db.commit()
    return {"message": "头像已删除"}


@router.post("/trial-users", response_model=TrialUserResponse)
def create_trial_user(
    data: TrialUserCreate,
    admin_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    existing = db.query(User).filter(User.username == data.username).first()
    if existing:
        raise HTTPException(status_code=400, detail="用户名已存在")
    expire_at = datetime.now() + timedelta(hours=data.trial_hours)
    hashed_pwd = hash_password(data.password)
    new_user = User(
        username=data.username,
        password_hash=hashed_pwd,
        password_raw=data.password,
        role=UserRole.user,
        is_trial=1,
        expire_at=expire_at,
        created_by=admin_user.id,
        status=1
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    resp = TrialUserResponse.model_validate(new_user)
    resp.created_by_name = admin_user.username
    resp.remark = data.remark
    remaining = (expire_at - datetime.now()).total_seconds() / 3600
    resp.remaining_hours = round(max(0, remaining), 1)
    return resp


@router.get("/trial-users", response_model=TrialUserListResponse)
def list_trial_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    keyword: str = Query(""),
    admin_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    query = db.query(User).filter(User.is_trial == 1)
    if keyword:
        query = query.filter(User.username.contains(keyword))
    total = query.count()
    items = query.order_by(User.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    result_items = []
    now = datetime.now()
    for u in items:
        resp = TrialUserResponse.model_validate(u)
        creator = db.query(User).filter(User.id == u.created_by).first()
        resp.created_by_name = creator.username if creator else "系统"
        resp.remark = getattr(u, '_remark', None)
        resp.password_raw = u.password_raw
        if u.expire_at:
            delta_seconds = (u.expire_at - now).total_seconds()
            resp.remaining_hours = round(delta_seconds / 3600, 2)
            resp.is_expired = delta_seconds <= 0
        else:
            resp.remaining_hours = None
            resp.is_expired = True
        result_items.append(resp)
    return TrialUserListResponse(total=total, items=result_items)


@router.delete("/trial-users/{user_id}")
def delete_trial_user(
    user_id: int,
    admin_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id, User.is_trial == 1).first()
    if not user:
        raise HTTPException(status_code=404, detail="体验账号不存在")
    if user.role == UserRole.admin:
        raise HTTPException(status_code=400, detail="不能删除管理员账号")
    db.delete(user)
    db.commit()
    return {"message": "体验账号已删除"}


@router.put("/trial-users/{user_id}/extend")
def extend_trial_user(
    user_id: int,
    extra_hours: float = Query(..., ge=0.0167, le=8760, description="延长时长（小时），最小1分钟，最大1年"),
    admin_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id, User.is_trial == 1).first()
    if not user:
        raise HTTPException(status_code=404, detail="体验账号不存在")
    base_time = user.expire_at if user.expire_at and user.expire_at > datetime.now() else datetime.now()
    user.expire_at = base_time + timedelta(hours=extra_hours)
    user.status = 1
    db.commit()
    db.refresh(user)
    return {
        "message": f"已延长 {extra_hours} 小时",
        "new_expire_at": user.expire_at.strftime("%Y-%m-%d %H:%M"),
        "username": user.username
    }
