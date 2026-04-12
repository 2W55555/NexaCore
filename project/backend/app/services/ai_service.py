import hashlib
import json
import re
import time
from typing import Optional, List, Dict, AsyncGenerator
import httpx
from openai import OpenAI, AsyncOpenAI

from app.config import settings
from app.models import User, CarModel, CarSellingPoint, Promotion, PromptTemplate


_ERROR_MAP = {
    "authentication": "API Key 认证失败，请检查 API Key 是否正确",
    "auth": "API Key 认证失败，请检查 API Key 是否正确",
    "invalid api key": "API Key 无效，请确认是否复制完整",
    "incorrect api key": "API Key 错误，请重新填写",
    "api key": "API Key 验证未通过，请检查密钥是否有效",
    "unauthorized": "认证未通过(401)，请检查 API Key 是否正确",
    "401": "认证失败(401)，请检查 API Key 是否有效",
    "forbidden": "访问被拒绝(403)，请确认账户权限",
    "403": "权限不足(403)，请联系服务商确认账户状态",
    "not found": "接口地址不存在(404)，请检查 API 地址是否正确",
    "404": "资源不存在(404)，请检查模型名称或 API 地址",
    "rate limit": "请求频率超限，请稍后再试",
    "429": "请求过于频繁(429)，请等待片刻后重试",
    "quota": "API 配额/余额不足，请充值或检查账户额度",
    "insufficient": "余额不足，请检查账户配额",
    "billing": "计费问题，请检查账户是否欠费",
    "timeout": "连接超时，请检查网络或 API 地址是否可访问",
    "timed out": "请求超时，AI 服务商响应过慢",
    "connection": "网络连接失败，请检查 API 地址和网络",
    "network": "网络异常，无法连接到 AI 服务商",
    "server error": "AI 服务商内部错误，请稍后重试",
    "500": "服务器内部错误(500)，请稍后重试",
    "502": "网关错误(502)，AI 服务暂时不可用",
    "503": "服务不可用(503)，AI 服务商正在维护",
    "bad gateway": "网关错误，AI 服务暂时不可用",
    "service unavailable": "服务暂不可用，请稍后再试",
    "model not found": "模型不存在，请在可用模型中选择正确的模型",
    "model": "模型不存在或不可用，请检查默认模型设置",
    "context length": "内容超出模型上下文长度限制，请缩短文本",
    "token": "Token 数量超限，请减少输入内容长度",
    "max tokens": "输出 Token 超限，请调整最大输出长度",
    "content filter": "内容被安全策略拦截，请调整输入内容",
    "moderation": "内容触发安全审核，请修改后重试",
    "governor": "API 网关拒绝请求，请检查 API Key 和账户状态",
}


def _translate_error(err_msg: str) -> str:
    lower = err_msg.lower()
    for eng, cn in _ERROR_MAP.items():
        if eng in lower:
            return cn
    return err_msg


class AIService:
    def __init__(self):
        self._clients: Dict[str, AsyncOpenAI] = {}

    def _get_client(self, user: User) -> Optional[AsyncOpenAI]:
        ai_config = user.ai_config or []
        if not ai_config:
            return None
        provider_cfg = ai_config[0] if isinstance(ai_config, list) else ai_config
        key = f"{provider_cfg.get('provider')}_{provider_cfg.get('base_url')}_{provider_cfg.get('api_key', '')[:12]}"
        if key not in self._clients:
            self._clients[key] = AsyncOpenAI(
                api_key=provider_cfg.get("api_key", ""),
                base_url=provider_cfg.get("base_url", "https://api.openai.com/v1"),
                timeout=60.0,
                max_retries=2
            )
        return self._clients[key]

    def clear_cache(self):
        self._clients.clear()

    async def test_connection(self, user: User, provider_index: int = 0) -> dict:
        ai_config = user.ai_config or []
        if not ai_config or provider_index >= len(ai_config):
            return {"success": False, "error": "未配置AI API"}
        cfg = ai_config[provider_index]
        try:
            client = OpenAI(
                api_key=cfg.get("api_key", ""),
                base_url=cfg.get("base_url", "https://api.openai.com/v1"),
                timeout=15.0
            )
            response = client.chat.completions.create(
                model=cfg.get("default_model", settings.AI_DEFAULT_MODEL),
                messages=[{"role": "user", "content": "回复OK"}],
                max_tokens=10
            )
            return {
                "success": True,
                "message": f"连接成功: {response.choices[0].message.content}",
                "model": cfg.get("default_model")
            }
        except Exception as e:
            return {"success": False, "error": _translate_error(str(e))}

    async def test_connection_raw(self, base_url: str, api_key: str, model: str) -> dict:
        try:
            client = OpenAI(
                api_key=api_key,
                base_url=base_url,
                timeout=15.0
            )
            response = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": "回复OK"}],
                max_tokens=10
            )
            return {
                "success": True,
                "message": f"连接成功: {response.choices[0].message.content}",
                "model": model
            }
        except Exception as e:
            return {"success": False, "error": _translate_error(str(e))}

    async def generate_stream(
        self,
        user: User,
        system_prompt: str,
        user_prompt: str,
        model_name: Optional[str] = None
    ) -> AsyncGenerator[str, None]:
        client = self._get_client(user)
        if not client:
            yield '{"error": "AI API未配置"}'
            return
        ai_config = (user.ai_config or [{}])[0]
        model = model_name or ai_config.get("default_model", settings.AI_DEFAULT_MODEL)
        try:
            stream = await client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=settings.AI_TEMPERATURE,
                max_tokens=settings.AI_MAX_TOKENS,
                stream=True
            )
            full_content = ""
            async for chunk in stream:
                delta = chunk.choices[0].delta.content
                if delta:
                    full_content += delta
                    yield delta
            yield "\n__STREAM_END__"
        except Exception as e:
            yield f'{{"error": "{_translate_error(str(e))}"}}'

    async def generate_once(
        self,
        user: User,
        system_prompt: str,
        user_prompt: str,
        model_name: Optional[str] = None
    ) -> tuple:
        client = self._get_client(user)
        if not client:
            raise Exception("AI API未配置")
        ai_config = (user.ai_config or [{}])[0]
        model = model_name or ai_config.get("default_model", settings.AI_DEFAULT_MODEL)
        start_time = time.time()
        try:
            response = await client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=settings.AI_TEMPERATURE,
                max_tokens=settings.AI_MAX_TOKENS
            )
            content = response.choices[0].message.content
            tokens = response.usage.total_tokens if response.usage else 0
            duration = int((time.time() - start_time) * 1000)
            provider = ai_config.get("provider", "unknown")
            return content, tokens, duration, provider, model
        except Exception as e:
            raise Exception(_translate_error(f"AI调用失败: {str(e)}"))


ai_service = AIService()
