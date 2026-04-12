from pydantic import BaseModel, Field
from typing import Optional, List, Any
from datetime import datetime
from decimal import Decimal


class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)


class UserCreate(UserBase):
    password: str = Field(..., min_length=6)


class UserLogin(BaseModel):
    username: str
    password: str


class UserResponse(UserBase):
    id: int
    role: str
    status: int
    avatar: Optional[str] = None
    is_trial: int = 0
    expire_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


class UpdateProfileRequest(BaseModel):
    username: Optional[str] = Field(None, min_length=3, max_length=50, description="新昵称")


class ChangePasswordRequest(BaseModel):
    old_password: str = Field(..., description="当前密码")
    new_password: str = Field(..., min_length=6, description="新密码（至少6位）")


class TrialUserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6)
    trial_hours: float = Field(..., ge=0.0167, le=8760, description="体验时长（小时），最小1分钟，最大1年")
    remark: Optional[str] = Field(None, max_length=200, description="备注说明")


class TrialUserResponse(UserResponse):
    expire_at: Optional[datetime] = None
    created_by_name: Optional[str] = None
    remark: Optional[str] = None
    remaining_hours: Optional[float] = None
    is_expired: bool = False
    password_raw: Optional[str] = None


class TrialUserListResponse(BaseModel):
    total: int
    items: List[TrialUserResponse]


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class AIConfigItem(BaseModel):
    provider: str
    display_name: str
    base_url: str
    api_key: str = ""
    models: List[str]
    default_model: str


class AIConfigUpdate(BaseModel):
    providers: List[AIConfigItem]


class AITestRequest(BaseModel):
    base_url: Optional[str] = None
    api_key: Optional[str] = None
    default_model: Optional[str] = None
    provider: str = "test"
    message: str = "你好，请回复OK测试连通性"


class BrandBase(BaseModel):
    name: str
    name_en: Optional[str] = None
    logo_url: Optional[str] = None
    sort_order: int = 0


class BrandCreate(BrandBase):
    pass


class BrandResponse(BrandBase):
    id: int
    status: int
    created_at: datetime

    class Config:
        from_attributes = True


class CarModelBase(BaseModel):
    brand_id: int
    series_name: str
    model_name: str
    price_min: Optional[Decimal] = None
    price_max: Optional[Decimal] = None
    category: Optional[str] = None
    cover_image: Optional[str] = None


class CarModelCreate(CarModelBase):
    pass


class CarModelResponse(CarModelBase):
    id: int
    status: int
    created_at: datetime
    brand: Optional[BrandResponse] = None

    class Config:
        from_attributes = True


class SellingPointBase(BaseModel):
    model_id: int
    category: str
    title: str
    content: str
    sort_order: int = 0


class SellingPointCreate(SellingPointBase):
    pass


class SellingPointResponse(SellingPointBase):
    id: int
    status: int
    created_at: datetime

    class Config:
        from_attributes = True


class PromotionBase(BaseModel):
    model_id: int
    promo_type: str
    title: str
    content: str
    discount_amount: Optional[Decimal] = None
    valid_from: Optional[datetime] = None
    valid_to: Optional[datetime] = None


class PromotionCreate(PromotionBase):
    pass


class PromotionResponse(PromotionBase):
    id: int
    is_active: int
    created_at: datetime

    class Config:
        from_attributes = True


class TemplateVariable(BaseModel):
    name: str
    label: str
    type: str = "text"
    default: str = ""
    required: bool = True
    options: Optional[List[str]] = None


class TemplateBase(BaseModel):
    name: str
    description: Optional[str] = None
    template_content: str
    variables: Optional[List[TemplateVariable]] = None


class TemplateCreate(TemplateBase):
    pass


class TemplateUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    template_content: Optional[str] = None
    variables: Optional[List[TemplateVariable]] = None


class TemplateResponse(TemplateBase):
    id: int
    user_id: int
    is_system: int
    is_default: int
    use_count: int
    status: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class TemplatePreviewRequest(BaseModel):
    template_id: int
    variables: dict = {}


class ScriptGenerateRequest(BaseModel):
    model_id: int
    template_id: Optional[int] = None
    style_type: str = "豪爽促销型"
    topic: str = ""
    variables: dict = {}
    options: dict = {
        "include_promotions": True,
        "include_price": True,
        "creativity_level": 0.7
    }


class ScriptResponse(BaseModel):
    id: int
    user_id: int
    model_id: int
    template_id: Optional[int]
    style_type: str
    topic: Optional[str]
    content: str
    content_hash: str
    similarity_score: Optional[Decimal]
    ai_provider: Optional[str]
    ai_model: Optional[str]
    generation_tokens: Optional[int]
    generation_duration: Optional[int]
    is_favorited: int
    export_count: int
    created_at: datetime
    model: Optional[CarModelResponse] = None
    template: Optional[TemplateResponse] = None

    class Config:
        from_attributes = True


class ScriptUpdate(BaseModel):
    content: Optional[str] = None
    style_type: Optional[str] = None
    topic: Optional[str] = None
    is_favorited: Optional[int] = None


class ScriptListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: List[ScriptResponse]


class DuplicateCheckRequest(BaseModel):
    model_id: int
    content_text: str


class DuplicateCheckResponse(BaseModel):
    is_duplicate: bool
    similarity_score: float
    most_similar_script: Optional[dict] = None
    suggestion: str


class ScriptExportRequest(BaseModel):
    script_ids: List[int]


class PaginatedCarModelResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: List[CarModelResponse]


class StatsOverview(BaseModel):
    total_scripts: int
    total_models: int
    total_brands: int
    today_scripts: int
    week_scripts: int
    style_distribution: dict
    top_models: List[dict]


class PaginatedParams(BaseModel):
    page: int = 1
    page_size: int = 20
    keyword: Optional[str] = None
    style_type: Optional[str] = None
    model_id: Optional[int] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    is_favorited: Optional[int] = None


class PolicyTemplateBase(BaseModel):
    name: str
    description: Optional[str] = None
    system_prompt: str
    analysis_prompt: Optional[str] = ""
    plan_prompt: Optional[str] = ""
    variables: Optional[List[dict]] = None


class PolicyTemplateCreate(PolicyTemplateBase):
    pass


class PolicyTemplateUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    system_prompt: Optional[str] = None
    analysis_prompt: Optional[str] = None
    plan_prompt: Optional[str] = None
    variables: Optional[List[dict]] = None


class PolicyTemplateResponse(PolicyTemplateBase):
    id: int
    user_id: int
    is_system: int
    is_default: int
    use_count: int
    status: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class PolicyInterpretationRequest(BaseModel):
    title: Optional[str] = None
    template_id: Optional[int] = None
    custom_prompts: Optional[dict] = None


class PolicyInterpretationResponse(BaseModel):
    id: int
    user_id: int
    title: str
    original_filename: Optional[str]
    summary: Optional[str]
    conclusion: Optional[str]
    monthly_plan: Optional[str]
    template_id: Optional[int]
    ai_provider: Optional[str]
    ai_model: Optional[str]
    generation_tokens: Optional[int]
    generation_duration: Optional[int]
    is_favorited: int
    export_count: int
    status: int
    created_at: datetime

    class Config:
        from_attributes = True


class PolicyListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: List[PolicyInterpretationResponse]


class AnnouncementCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    content: str = Field(..., min_length=1)
    announcement_type: str = "notice"
    priority: int = 0
    is_pinned: int = 0


class AnnouncementUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    content: Optional[str] = Field(None, min_length=1)
    announcement_type: Optional[str] = None
    priority: Optional[int] = None
    is_pinned: Optional[int] = None
    is_active: Optional[int] = None


class AnnouncementResponse(BaseModel):
    id: int
    title: str
    content: str
    announcement_type: str
    priority: int
    is_pinned: int
    is_active: int
    created_by: int
    creator_name: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class AnnouncementListResponse(BaseModel):
    total: int
    items: List[AnnouncementResponse]


class FeishuSendRequest(BaseModel):
    task_type: str  # "policy" or "script"
    source_id: int
    chat_id: Optional[str] = ""  # 飞书群聊ID，为空则使用默认配置
    app_id: Optional[str] = ""  # 飞书App ID，为空则使用最近更新的配置


class FeishuConfigUpdate(BaseModel):
    app_id: str
    app_secret: str
    default_chat_id: Optional[str] = None


class FeishuResponse(BaseModel):
    task_id: int
    status: str
    feishu_task_id: Optional[str] = None
    message: str


class LiveRoomCreate(BaseModel):
    platform: str  # douyin, kuaishou, video_account
    room_id: str
    room_title: Optional[str] = None
    anchor_name: Optional[str] = None
    cover_url: Optional[str] = None
    auth_config: Optional[dict] = None  # 平台授权配置


class LiveRoomUpdate(BaseModel):
    room_title: Optional[str] = None
    anchor_name: Optional[str] = None
    cover_url: Optional[str] = None
    auth_config: Optional[dict] = None
    status: Optional[str] = None


class LiveRoomResponse(BaseModel):
    id: int
    user_id: int
    platform: str
    room_id: str
    room_title: Optional[str]
    anchor_name: Optional[str]
    cover_url: Optional[str]
    status: str
    auth_config: Optional[dict]
    last_sync_time: Optional[datetime]
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True


class LiveMonitorRecordResponse(BaseModel):
    id: int
    room_id_col: int
    record_time: datetime
    viewer_count: int
    like_count: int
    comment_count: int
    gift_count: int
    new_follower_count: int
    total_sales_amount: Optional[Decimal]
    product_click_count: int
    share_count: int
    duration_minutes: int

    class Config:
        from_attributes = True


class LiveAnalysisRequest(BaseModel):
    room_id: int
    report_type: str = "full"  # full, summary, realtime
    analysis_options: Optional[dict] = None


class LiveAnalysisReportResponse(BaseModel):
    id: int
    room_id_col: int
    user_id: int
    report_type: str
    overall_score: Optional[Decimal]
    audience_engagement_score: Optional[Decimal]
    content_quality_score: Optional[Decimal]
    conversion_rate_score: Optional[Decimal]

    total_viewers: int
    peak_viewers: int
    avg_view_duration: int
    total_interactions: int
    interaction_rate: Optional[Decimal]

    highlights: Optional[list]
    weak_points: Optional[list]
    audience_analysis: Optional[dict]
    content_suggestions: Optional[str]
    optimization_plan: Optional[str]
    competitor_comparison: Optional[dict]
    ai_insights: Optional[dict]
    ai_model_used: Optional[str]
    generation_tokens: Optional[int]
    generation_duration: Optional[int]

    status: str
    error_message: Optional[str]
    created_at: datetime
    completed_at: Optional[datetime]

    class Config:
        from_attributes = True


class PlatformAuthRequest(BaseModel):
    platform: str  # douyin, kuaishou, video_account
    app_key: Optional[str] = None
    app_secret: Optional[str] = None
    access_token: Optional[str] = None
    refresh_token: Optional[str] = None
    extra_config: Optional[dict] = None


class PlatformAuthResponse(BaseModel):
    platform: str
    is_authorized: bool
    auth_url: Optional[str] = None
    message: str
    expires_at: Optional[datetime] = None


class LiveUrlAnalyzeRequest(BaseModel):
    live_url: str  # 直播间链接
    platform: str  # douyin, kuaishou, video_account
    analysis_type: str = "full"  # full, quick, deep
    options: Optional[dict] = None


class LiveTaskResponse(BaseModel):
    task_id: str
    status: str  # pending, recording, transcribing, analyzing, generating, completed, failed
    progress: int = 0  # 0-100
    stage: Optional[str] = None  # 当前阶段描述
    live_url: Optional[str] = None
    platform: Optional[str] = None
    room_title: Optional[str] = None
    report_id: Optional[int] = None
    pdf_url: Optional[str] = None
    error_message: Optional[str] = None
    created_at: datetime
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class LiveTaskListResponse(BaseModel):
    total: int
    items: List[LiveTaskResponse]


class PDFExportRequest(BaseModel):
    report_id: int
    format: str = "pdf"  # pdf, markdown, html
    include_raw_data: bool = False
    template: str = "professional"  # professional, simple, detailed
