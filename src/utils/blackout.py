"""Временные окна отключения приёма кодов. См. описание в MAX-версии.
Интервал [start, end), время московское, end не входит в окно.
"""
import logging
from datetime import datetime

import pytz

from src.utils.config_loader import ConfigLoader

logger = logging.getLogger(__name__)

MOSCOW_TZ = pytz.timezone("Europe/Moscow")

DEFAULT_BLACKOUT_MESSAGE = (
    "🎄 <b>Приём кодов временно приостановлен.</b>\n"
    "Пожалуйста, отправьте код позже — бот скоро возобновит работу."
)


def _parse_moscow_datetime(value):
    try:
        dt = datetime.fromisoformat(value)
    except (TypeError, ValueError):
        logger.error("Blackout period has invalid datetime: %r", value)
        return None
    if dt.tzinfo is None:
        return MOSCOW_TZ.localize(dt)
    return dt.astimezone(MOSCOW_TZ)


def _normalize_now(now):
    if now is None:
        return datetime.now(MOSCOW_TZ)
    if now.tzinfo is None:
        return MOSCOW_TZ.localize(now)
    return now.astimezone(MOSCOW_TZ)


def get_active_blackout(now=None):
    now = _normalize_now(now)
    for period in ConfigLoader.get_config().get("blackout_periods", []):
        if not isinstance(period, dict):
            logger.warning("Skipping malformed blackout period: %r", period)
            continue
        start = _parse_moscow_datetime(period.get("start"))
        end = _parse_moscow_datetime(period.get("end"))
        if start is None or end is None:
            continue
        if start >= end:
            logger.warning("Blackout period start >= end: %r", period)
            continue
        if start <= now < end:
            return period
    return None


def is_blackout_active(now=None) -> bool:
    return get_active_blackout(now) is not None


def get_blackout_message(now=None):
    period = get_active_blackout(now)
    if period is None:
        return None
    message = period.get("message")
    if isinstance(message, str) and message.strip():
        return message
    return DEFAULT_BLACKOUT_MESSAGE