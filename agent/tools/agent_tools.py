"""Agent 工具函数集。

提供给 ReAct Agent 调用的 7 个工具。
优化：使用 @lru_cache 惰性加载外部数据，移除全局可变状态。
"""

from __future__ import annotations

import csv
import functools
import ipaddress
import json
import random
import re
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import urlopen

from langchain_core.tools import tool
from rag.rag_service import RagSummarizeService
from utils.config_handler import agent_conf
from utils.logger_handler import logger
from utils.path_tool import get_abs_path
from utils.exceptions import ExternalServiceError


# ── 常量 ──────────────────────────────────────────

_USER_IDS = ["1001", "1002", "1003", "1004", "1005", "1006", "1007", "1008", "1009", "1010"]
_MONTHS = [
    "2025-01", "2025-02", "2025-03", "2025-04", "2025-05", "2025-06",
    "2025-07", "2025-08", "2025-09", "2025-10", "2025-11", "2025-12",
]
_GAODE_BASE_URL = str(agent_conf.get("gaode_base_url", "https://restapi.amap.com"))
_GAODE_TIMEOUT = float(agent_conf.get("gaode_timeout", 5))

_rag = RagSummarizeService()


# ── 高德 API 辅助函数 ────────────────────────────

def _is_valid_ipv4(ip: str) -> bool:
    try:
        ipaddress.IPv4Address(ip)
        return True
    except (ipaddress.AddressValueError, ValueError):
        return False


def _get_public_ip() -> str:
    ip_sources: list[str] = agent_conf.get("public_ip_sources", ["https://ipv4.icanhazip.com"])
    timeout = float(agent_conf.get("public_ip_timeout", 3))
    for source in ip_sources:
        try:
            with urlopen(source, timeout=timeout) as resp:
                ip = resp.read().decode("utf-8").strip()
                if _is_valid_ipv4(ip):
                    return ip
        except (URLError, HTTPError, OSError, ValueError):
            continue
    return ""


def _gaode_get(path: str, params: dict) -> dict:
    gaode_key = (agent_conf.get("gaodekey") or "").strip()
    if not gaode_key:
        raise ExternalServiceError("agent.yml 中未配置 gaodekey")

    query = dict(params)
    query["key"] = gaode_key
    url = f"{_GAODE_BASE_URL}{path}?{urlencode(query)}"

    try:
        with urlopen(url, timeout=_GAODE_TIMEOUT) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except HTTPError as e:
        raise ExternalServiceError(f"高德 HTTP 错误: {e.code}") from e
    except URLError as e:
        raise ExternalServiceError(f"高德网络错误: {e.reason}") from e


def _resolve_city_to_adcode(city: str) -> tuple[str, str]:
    geo = _gaode_get("/v3/geocode/geo", {"address": city})
    if geo.get("status") != "1" or not geo.get("geocodes"):
        raise ExternalServiceError(f"城市解析失败: {geo.get('info', 'unknown')}")

    first = geo["geocodes"][0]
    adcode = first.get("adcode")
    if not adcode:
        raise ExternalServiceError("城市解析成功但未返回 adcode")

    resolved_city: str = first.get("city") or first.get("district") or city
    if isinstance(resolved_city, list):
        resolved_city = "".join(resolved_city)
    return str(resolved_city), str(adcode)


# ── 工具函数 ─────────────────────────────────────


@tool(description="获取指定城市的天气，以消息字符串的形式返回")
def get_weather(city: str) -> str:
    if not city or not city.strip():
        return "未提供城市名称，无法查询天气"

    try:
        resolved_city, adcode = _resolve_city_to_adcode(city.strip())
        weather = _gaode_get("/v3/weather/weatherInfo", {"city": adcode, "extensions": "base"})

        if weather.get("status") != "1" or not weather.get("lives"):
            return f"城市{resolved_city}天气查询失败：{weather.get('info', 'unknown')}"

        live = weather["lives"][0]
        return (
            f"城市{resolved_city}天气为{live.get('weather', '未知')}，"
            f"气温{live.get('temperature', '未知')}摄氏度，"
            f"空气湿度{live.get('humidity', '未知')}%，"
            f"{live.get('winddirection', '未知')}风{live.get('windpower', '未知')}级，"
            f"数据发布时间{live.get('reporttime', '未知')}。"
        )
    except Exception as e:
        logger.error("[get_weather] 天气查询失败 city=%s err=%s", city, e)
        return f"城市{city}天气查询失败，请稍后重试"


@tool(description="获取用户所在城市的名称，以纯字符串形式返回")
def get_user_location() -> str:
    try:
        public_ip = _get_public_ip()
        params = {"ip": public_ip} if public_ip else {}
        ip_info = _gaode_get("/v3/ip", params)

        if ip_info.get("status") != "1":
            logger.warning(
                "[get_user_location] 高德返回失败 info=%s ip=%s",
                ip_info.get("info"), public_ip or "none",
            )
            return "未知城市"

        city = str(ip_info.get("city", "") or "").strip()
        province = str(ip_info.get("province", "") or "").strip()
        return city or province or "未知城市"

    except Exception as e:
        logger.error("[get_user_location] 定位失败 err=%s", e)
        return "未知城市"


@tool(description="从向量存储中检索参考资料")
def rag_summarize(query: str) -> str:
    return _rag.rag_summarize(query)


@tool(description="获取用户的ID，以纯字符串形式返回")
def get_user_id() -> str:
    return random.choice(_USER_IDS)


@tool(description="获取当前月份，以纯字符串形式返回")
def get_current_month() -> str:
    return random.choice(_MONTHS)


# ── 外部数据管理（惰性加载 + lru_cache） ──────────


@functools.lru_cache(maxsize=1)
def _load_external_data() -> dict[str, dict[str, dict[str, str]]]:
    external_data_path = Path(get_abs_path(agent_conf["external_data_path"]))
    if not external_data_path.exists():
        raise FileNotFoundError(f"外部数据文件 {external_data_path} 不存在")

    data: dict[str, dict[str, dict[str, str]]] = {}
    with open(external_data_path, "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            uid = row["用户ID"].strip()
            month = row["时间"].strip()
            data.setdefault(uid, {})[month] = {
                "特征": row["特征"].strip(),
                "效率": row["清洁效率"].strip(),
                "耗材": row["耗材"].strip(),
                "对比": row["对比"].strip(),
            }
    return data


@tool(description="从外部系统中获取指定用户在指定月份的使用记录，以纯字符串形式返回，如果未检索到返回空字符串")
def fetch_external_data(user_id: str, month: str) -> str:
    all_data = _load_external_data()
    try:
        data = all_data[user_id][month]
        return (
            f"用户ID：{user_id}\n"
            f"月份：{month}\n"
            f"特征：{data['特征']}\n"
            f"清洁效率：{data['效率']}\n"
            f"耗材状态：{data['耗材']}\n"
            f"同类对比：{data['对比']}"
        )
    except KeyError:
        logger.warning("[fetch_external_data] 未能检索到用户 %s 在 %s 的使用记录", user_id, month)
        return ""


@tool(description="无入参，无返回值，调用后触发中间件自动为报告生成的场景动态注入上下文信息，为后续提示词切换提供上下文信息")
def fill_context_for_report() -> str:
    return "fill_context_for_report已调用"


# ── 工具注册 ─────────────────────────────────────

ALL_TOOLS = [
    rag_summarize,
    get_weather,
    get_user_location,
    get_user_id,
    get_current_month,
    fetch_external_data,
    fill_context_for_report,
]

__all__ = [
    "rag_summarize", "get_weather", "get_user_location", "get_user_id",
    "get_current_month", "fetch_external_data", "fill_context_for_report",
    "ALL_TOOLS",
]
