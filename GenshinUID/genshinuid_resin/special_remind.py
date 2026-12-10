"""体力邮箱提醒：开启后树脂溢出走邮箱，优先于群/私聊推送。"""

from __future__ import annotations

import re
from typing import Dict, Tuple, Optional, Protocol, TypedDict, runtime_checkable

from gsuid_core.i18n import t
from gsuid_core.logger import logger
from gsuid_core.subscribe import gs_subscribe
from gsuid_core.meta_plugins import import_api

SPECIAL_TASK = "[原神] 特别提醒"
EMAIL_REMIND_NAMES = ("邮箱提醒", "特别提醒")
_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def is_email_remind_text(text: str) -> bool:
    return text.startswith(EMAIL_REMIND_NAMES)


def default_qq_email(user_id: str) -> str:
    return f"{user_id}@qq.com"


def extract_email(text: str) -> Optional[str]:
    for part in text.replace(",", " ").split():
        if _EMAIL_RE.match(part):
            return part
    return None


def compose_resin_mail(uid: str, current: int, threshold: str) -> Tuple[str, str]:
    subject = f"【邮箱提醒】原神体力即将溢出 - UID{uid}"
    body = f"UID{uid} 的树脂/体力快满了。\n当前体力：{current}\n你设置的阈值：{threshold}\n请尽快上线清理体力。\n"
    return subject, body


async def get_special_email_map() -> Dict[str, str]:
    rows = await gs_subscribe.get_subscribe(SPECIAL_TASK)
    result: Dict[str, str] = {}
    if not rows:
        return result
    for item in rows:
        if item.uid and item.extra_message and _EMAIL_RE.match(item.extra_message):
            result[str(item.uid)] = item.extra_message
    return result


class _MailSendResult(TypedDict):
    ok: bool
    message: str


@runtime_checkable
class _MailApi(Protocol):
    async def send(self, *, to: str, subject: str, body: str) -> _MailSendResult: ...


def _resolve_mail_api() -> _MailApi | None:
    # 商店克隆目录名为 GsMail、provides 为 mail，本地开发目录可能为 gscore_mail
    for key in ("mail", "GsMail", "gscore_mail"):
        mod = import_api(key)
        if mod is not None and isinstance(mod, _MailApi):
            return mod
    return None


async def send_resin_special_mail(email: str, uid: str, current: int, threshold: str) -> bool:
    subject, body = compose_resin_mail(uid, current, threshold)
    mail_api = _resolve_mail_api()
    if mail_api is None:
        logger.warning(t("log.genshinuid.mail_plugin_missing"))
        return False

    result = await mail_api.send(to=email, subject=subject, body=body)
    if result["ok"]:
        logger.info(t("log.genshinuid.mail_sent", uid=uid, email=email, current=current))
        return True
    logger.warning(t("log.genshinuid.mail_fail", uid=uid, email=email, message=result["message"]))
    return False
