from sqlalchemy import Column, Integer, String, Text, DateTime, Enum, DECIMAL, Boolean, JSON, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import enum


class UserRole(str, enum.Enum):
    admin = "admin"
    user = "user"


class CarCategory(str, enum.Enum):
    SUV = "SUV"
    SEDAN = "SEDAN"
    MPV = "MPV"
    EV = "EV"
    PHEV = "PHEV"


class PromoType(str, enum.Enum):
    PRICE_OFF = "PRICE_OFF"
    SUBSIDY = "SUBSIDY"
    INSTALLMENT = "INSTALLMENT"
    GIFT = "GIFT"
    LIMITED = "LIMITED"


class ExportFormat(str, enum.Enum):
    EXCEL = "EXCEL"
    PDF = "PDF"
    WORD = "WORD"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    password_raw = Column(String(255), nullable=True)
    role = Column(Enum(UserRole), default=UserRole.user)
    status = Column(Integer, default=1)
    avatar = Column(String(500), nullable=True)
    is_trial = Column(Integer, default=0)
    expire_at = Column(DateTime, nullable=True)
    ai_config = Column(JSON)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    scripts = relationship("Script", back_populates="user")
    templates = relationship("PromptTemplate", back_populates="user")


class Brand(Base):
    __tablename__ = "brands"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    name_en = Column(String(100))
    logo_url = Column(String(500))
    sort_order = Column(Integer, default=0)
    status = Column(Integer, default=1)
    created_at = Column(DateTime, server_default=func.now())

    models = relationship("CarModel", back_populates="brand")


class CarModel(Base):
    __tablename__ = "car_models"

    id = Column(Integer, primary_key=True, autoincrement=True)
    brand_id = Column(Integer, ForeignKey("brands.id"), nullable=False)
    series_name = Column(String(100), nullable=False)
    model_name = Column(String(200), nullable=False)
    price_min = Column(DECIMAL(10, 2))
    price_max = Column(DECIMAL(10, 2))
    category = Column(Enum(CarCategory))
    cover_image = Column(String(500))
    status = Column(Integer, default=1)
    created_at = Column(DateTime, server_default=func.now())

    brand = relationship("Brand", back_populates="models")
    selling_points = relationship("CarSellingPoint", back_populates="model")
    promotions = relationship("Promotion", back_populates="model")
    scripts = relationship("Script", back_populates="model")


class CarSellingPoint(Base):
    __tablename__ = "car_selling_points"

    id = Column(Integer, primary_key=True, autoincrement=True)
    model_id = Column(Integer, ForeignKey("car_models.id"), nullable=False)
    category = Column(String(50), nullable=False)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    sort_order = Column(Integer, default=0)
    status = Column(Integer, default=1)
    created_at = Column(DateTime, server_default=func.now())

    model = relationship("CarModel", back_populates="selling_points")


class Promotion(Base):
    __tablename__ = "promotions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    model_id = Column(Integer, ForeignKey("car_models.id"), nullable=False)
    promo_type = Column(Enum(PromoType), nullable=False)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    discount_amount = Column(DECIMAL(10, 2))
    valid_from = Column(DateTime)
    valid_to = Column(DateTime)
    is_active = Column(Integer, default=1)
    created_at = Column(DateTime, server_default=func.now())

    model = relationship("CarModel", back_populates="promotions")


class PromptTemplate(Base):
    __tablename__ = "prompt_templates"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String(100), nullable=False)
    description = Column(String(500))
    template_content = Column(Text, nullable=False)
    variables = Column(JSON)
    is_system = Column(Integer, default=0)
    is_default = Column(Integer, default=0)
    use_count = Column(Integer, default=0)
    status = Column(Integer, default=1)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    user = relationship("User", back_populates="templates")
    scripts = relationship("Script", back_populates="template")


class Script(Base):
    __tablename__ = "scripts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    model_id = Column(Integer, ForeignKey("car_models.id"), nullable=False)
    template_id = Column(Integer, ForeignKey("prompt_templates.id"))
    style_type = Column(String(50), nullable=False)
    topic = Column(String(200))
    content = Column(Text, nullable=False)
    content_hash = Column(String(64), nullable=False, unique=True)
    similarity_vector = Column(JSON)
    similarity_score = Column(DECIMAL(5, 4))
    ai_provider = Column(String(50))
    ai_model = Column(String(100))
    generation_tokens = Column(Integer)
    generation_duration = Column(Integer)
    is_favorited = Column(Integer, default=0)
    export_count = Column(Integer, default=0)
    status = Column(Integer, default=1)
    created_at = Column(DateTime, server_default=func.now())

    user = relationship("User", back_populates="scripts")
    model = relationship("CarModel", back_populates="scripts")
    template = relationship("PromptTemplate", back_populates="scripts")
    exports = relationship("ScriptExport", back_populates="script")


class ScriptExport(Base):
    __tablename__ = "script_exports"

    id = Column(Integer, primary_key=True, autoincrement=True)
    script_id = Column(Integer, ForeignKey("scripts.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    file_name = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer)
    export_format = Column(Enum(ExportFormat), default=ExportFormat.EXCEL)
    export_time = Column(DateTime, server_default=func.now())

    script = relationship("Script", back_populates="exports")


class OperationLog(Base):
    __tablename__ = "operation_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    module = Column(String(50), nullable=False)
    action = Column(String(50), nullable=False)
    target_id = Column(Integer)
    detail = Column(JSON)
    ip_address = Column(String(45))
    created_at = Column(DateTime, server_default=func.now())


class PolicyInterpretation(Base):
    __tablename__ = "policy_interpretations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(255), nullable=False)
    original_filename = Column(String(255))
    document_content = Column(Text)
    summary = Column(Text)
    conclusion = Column(Text)
    monthly_plan = Column(Text)
    template_id = Column(Integer, ForeignKey("policy_templates.id"))
    ai_provider = Column(String(50))
    ai_model = Column(String(100))
    generation_tokens = Column(Integer)
    generation_duration = Column(Integer)
    is_favorited = Column(Integer, default=0)
    export_count = Column(Integer, default=0)
    status = Column(Integer, default=1)
    created_at = Column(DateTime, server_default=func.now())

    user = relationship("User")


class SystemSetting(Base):
    __tablename__ = "system_settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    setting_key = Column(String(100), nullable=False, unique=True)
    setting_value = Column(Text)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    updated_by = Column(Integer, ForeignKey("users.id"))


class Announcement(Base):
    __tablename__ = "announcements"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    announcement_type = Column(String(20), default="notice")
    priority = Column(Integer, default=0)
    is_pinned = Column(Integer, default=0)
    is_active = Column(Integer, default=1)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    creator = relationship("User", foreign_keys=[created_by])


class FeishuTask(Base):
    __tablename__ = "feishu_tasks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    task_type = Column(String(20), nullable=False)
    source_id = Column(Integer, nullable=False)
    source_title = Column(String(255))
    feishu_task_id = Column(String(100))
    feishu_chat_id = Column(String(100))
    status = Column(String(20), default="pending")
    error_message = Column(Text)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, server_default=func.now())


class PolicyTemplate(Base):
    __tablename__ = "policy_templates"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String(100), nullable=False)
    description = Column(String(500))
    system_prompt = Column(Text, nullable=False)
    analysis_prompt = Column(Text)
    plan_prompt = Column(Text)
    variables = Column(JSON)
    is_system = Column(Integer, default=0)
    is_default = Column(Integer, default=0)
    use_count = Column(Integer, default=0)
    status = Column(Integer, default=1)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    user = relationship("User")


class LiveStreamPlatform(str, enum.Enum):
    DOUYIN = "douyin"
    KUAISHOU = "kuaishou"
    VIDEO_ACCOUNT = "video_account"


class LiveStreamStatus(str, enum.Enum):
    LIVE = "live"
    ENDED = "ended"
    SCHEDULED = "scheduled"


class LiveRoom(Base):
    __tablename__ = "live_rooms"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    platform = Column(Enum(LiveStreamPlatform), nullable=False)
    room_id = Column(String(100), nullable=False)
    room_title = Column(String(255))
    anchor_name = Column(String(100))
    cover_url = Column(String(500))
    live_url = Column(Text)
    status = Column(Enum(LiveStreamStatus), default=LiveStreamStatus.SCHEDULED)
    auth_config = Column(JSON)
    is_recording = Column(Integer, default=0)
    record_file_path = Column(Text)
    last_live_at = Column(DateTime)
    last_sync_time = Column(DateTime)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    user = relationship("User")
    monitor_records = relationship("LiveMonitorRecord", back_populates="room")
    analysis_reports = relationship("LiveAnalysisReport", back_populates="room")
    tasks = relationship("LiveTask", back_populates="room_ref")


class LiveMonitorRecord(Base):
    __tablename__ = "live_monitor_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    room_id_col = Column(Integer, ForeignKey("live_rooms.id"), nullable=False)
    record_time = Column(DateTime, server_default=func.now())
    viewer_count = Column(Integer, default=0)
    like_count = Column(Integer, default=0)
    comment_count = Column(Integer, default=0)
    gift_count = Column(Integer, default=0)
    new_follower_count = Column(Integer, default=0)
    total_sales_amount = Column(DECIMAL(12, 2), default=0)
    product_click_count = Column(Integer, default=0)
    share_count = Column(Integer, default=0)
    duration_minutes = Column(Integer, default=0)
    raw_data = Column(JSON)

    room = relationship("LiveRoom", back_populates="monitor_records")


class LiveAnalysisReport(Base):
    __tablename__ = "live_analysis_reports"

    id = Column(Integer, primary_key=True, autoincrement=True)
    task_id = Column(Integer, ForeignKey("live_tasks.id"), nullable=True)
    room_id_col = Column(Integer, ForeignKey("live_rooms.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    report_type = Column(String(50), default="full")
    overall_score = Column(DECIMAL(3, 1))
    audience_engagement_score = Column(DECIMAL(3, 1))
    content_quality_score = Column(DECIMAL(3, 1))
    conversion_rate_score = Column(DECIMAL(3, 1))

    total_viewers = Column(Integer, default=0)
    peak_viewers = Column(Integer, default=0)
    avg_view_duration = Column(Integer, default=0)
    total_interactions = Column(Integer, default=0)
    interaction_rate = Column(DECIMAL(5, 2))

    highlights = Column(JSON)
    weak_points = Column(JSON)
    audience_analysis = Column(JSON)
    content_suggestions = Column(Text)
    optimization_plan = Column(Text)
    competitor_comparison = Column(JSON)
    ai_insights = Column(JSON)

    transcript = Column(Text)
    script_analysis = Column(JSON)  # 逐句分析结果 [{text, score, type, good_points, bad_points, suggestion, improved_version}]

    ai_model_used = Column(String(100))
    generation_tokens = Column(Integer)
    generation_duration = Column(Integer)

    status = Column(String(20), default="completed")
    error_message = Column(Text)
    created_at = Column(DateTime, server_default=func.now())
    completed_at = Column(DateTime)

    user = relationship("User")
    room = relationship("LiveRoom", back_populates="analysis_reports")


class LiveTaskStatus(str, enum.Enum):
    PENDING = "pending"
    RECORDING = "recording"
    TRANSCRIBING = "transcribing"
    ANALYZING = "analyzing"
    GENERATING = "generating"
    COMPLETED = "completed"
    FAILED = "failed"


class LiveTask(Base):
    __tablename__ = "live_tasks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    task_id = Column(String(50), unique=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    live_url = Column(Text, nullable=False)
    platform = Column(Enum(LiveStreamPlatform), nullable=False)
    room_id = Column(Integer, ForeignKey("live_rooms.id"), nullable=True)

    status = Column(Enum(LiveTaskStatus), default=LiveTaskStatus.PENDING)
    progress = Column(Integer, default=0)
    stage = Column(String(50))

    analysis_type = Column(String(20), default="full")
    options = Column(JSON)

    report_id = Column(Integer, ForeignKey("live_analysis_reports.id"), nullable=True)
    pdf_path = Column(Text)
    pdf_url = Column(Text)

    error_message = Column(Text)
    raw_data = Column(JSON)
    transcript = Column(Text)

    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    completed_at = Column(DateTime)

    user = relationship("User")
    report = relationship("LiveAnalysisReport", foreign_keys=[report_id])
    room_ref = relationship("LiveRoom", foreign_keys=[room_id])
