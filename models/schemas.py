"""Pydantic v2 数据模型定义。

所有数据模型集中管理，使用 Pydantic v2 特性：
- `model_json_schema()` → 生成 JSON Schema 直接用于 LLM function call
- `field_validator` / `model_validator` → 运行时数据校验
- `Field(description=...)` → 自文档化字段，同时作为 LLM tool parameter 描述
"""

from __future__ import annotations

from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator


# ── 枚举 ──────────────────────────────────────────


class ModelRole(str, Enum):
    """LLM 消息角色。"""

    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"


# ── LLM 消息与请求 ────────────────────────────────


class ChatMessage(BaseModel):
    """单条聊天消息。"""

    role: Literal["system", "user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    """LLM 聊天请求（支持 Pydantic → JSON Schema → function call）。"""

    model: str = Field(default="qwen3-max", description="模型名称")
    messages: list[ChatMessage] = Field(description="对话消息列表")
    temperature: float = Field(default=0.7, ge=0.0, le=2.0, description="采样温度 0~2")
    max_tokens: int | None = Field(default=None, ge=1, description="最大输出 token 数")

    @field_validator("temperature")
    @classmethod
    def validate_temperature(cls, v: float) -> float:
        if not 0.0 <= v <= 2.0:
            raise ValueError("temperature 必须在 0-2 之间")
        return v


# ── 天气 / 位置 ───────────────────────────────────


class WeatherResult(BaseModel):
    """天气查询结果。"""

    city: str = Field(description="城市名称")
    condition: str = Field(description="天气状况，如'晴'、'多云'")
    temperature: str = Field(description="当前气温（摄氏度）")
    humidity: str = Field(description="空气湿度百分比")
    wind_direction: str = Field(description="风向")
    wind_power: str = Field(description="风力等级")
    report_time: str = Field(description="数据发布时间")

    def to_natural_language(self) -> str:
        """转换为自然语言描述。"""
        return (
            f"城市{self.city}天气为{self.condition}，气温{self.temperature}摄氏度，"
            f"空气湿度{self.humidity}%，{self.wind_direction}风{self.wind_power}级，"
            f"数据发布时间{self.report_time}。"
        )


class LocationResult(BaseModel):
    """IP 定位结果。"""

    city: str = Field(default="未知城市", description="城市名称")
    province: str = Field(default="", description="省份名称")


# ── 外部数据 ──────────────────────────────────────


class UserExternalRecord(BaseModel):
    """用户在特定月份的外部使用记录。"""

    user_id: str = Field(description="用户 ID")
    month: str = Field(description="月份，格式 YYYY-MM")
    feature: str = Field(description="使用特征")
    efficiency: str = Field(description="清洁效率")
    consumables: str = Field(description="耗材状态")
    comparison: str = Field(description="同类对比")

    def to_report_text(self) -> str:
        """转为报告文本。"""
        return (
            f"用户ID：{self.user_id}\n"
            f"月份：{self.month}\n"
            f"特征：{self.feature}\n"
            f"清洁效率：{self.efficiency}\n"
            f"耗材状态：{self.consumables}\n"
            f"同类对比：{self.comparison}"
        )


# ── 配置模型 ──────────────────────────────────────


class AgentConfig(BaseModel):
    """Agent 配置（带运行时校验）。"""

    external_data_path: str = Field(description="外部 CSV 数据路径")
    gaodekey: str = Field(default="", description="高德地图 Web API Key")
    gaode_base_url: str = Field(default="https://restapi.amap.com", description="高德 API 基础 URL")
    gaode_timeout: float = Field(default=5.0, ge=1.0, le=30.0, description="高德 API 超时（秒）")
    public_ip_sources: list[str] = Field(
        default_factory=lambda: ["https://ipv4.icanhazip.com"],
        description="公网 IP 探测源列表",
    )
    public_ip_timeout: float = Field(default=3.0, ge=1.0, le=10.0, description="IP 探测超时（秒）")

    @field_validator("gaodekey")
    @classmethod
    def validate_gaodekey(cls, v: str) -> str:
        v = (v or "").strip()
        if not v:
            raise ValueError("高德 API Key 不能为空，请在 config/agent.yml 中配置")
        return v


class ChromaConfig(BaseModel):
    """Chroma 向量库配置。"""

    collection_name: str = Field(default="agent", description="向量库集合名称")
    persist_directory: str = Field(default="chroma_db", description="持久化目录")
    k: int = Field(default=3, ge=1, le=50, description="检索返回文档数")
    data_path: str = Field(default="data", description="知识库文档目录")
    md5_hex_store: str = Field(default="md5.text", description="MD5 去重记录文件")
    allow_knowledge_file_type: list[str] = Field(
        default_factory=lambda: ["txt", "pdf"],
        description="允许的知识库文件后缀",
    )
    chunk_size: int = Field(default=200, ge=50, le=10000, description="文本分块大小")
    chunk_overlap: int = Field(default=20, ge=0, description="分块重叠长度")
    separators: list[str] = Field(
        default_factory=lambda: ["\n\n", "\n", "。", ".", "！", "？", " ", ""],
        description="文本分割符（按优先级排序）",
    )

    @model_validator(mode="after")
    def validate_overlap(self) -> "ChromaConfig":
        if self.chunk_overlap >= self.chunk_size:
            raise ValueError(
                f"chunk_overlap ({self.chunk_overlap}) 必须小于 chunk_size ({self.chunk_size})"
            )
        return self


class RAGConfig(BaseModel):
    """RAG 模型配置。"""

    chat_model_name: str = Field(default="qwen3-max", description="对话大模型名称")
    embedding_model_name: str = Field(default="text-embedding-v4", description="向量化模型名称")
