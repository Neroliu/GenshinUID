from __future__ import annotations

import asyncio
import importlib.util
from types import ModuleType
from pathlib import Path

from gsuid_core.meta_plugins import import_api, register_meta_plugin, unregister_meta_plugin

_PLUGIN_ROOT = Path(__file__).resolve().parents[1]
_MOD_FILE = _PLUGIN_ROOT / "GenshinUID" / "genshinuid_resin" / "special_remind.py"


def _load_special_remind() -> ModuleType:
    spec = importlib.util.spec_from_file_location("test_special_remind_mod", _MOD_FILE)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_MOD = _load_special_remind()


def _make_fake_mail_module(
    calls: list[tuple[str, str, str]],
    *,
    ok: bool = True,
    message: str = "sent",
) -> ModuleType:
    mod = ModuleType("plugins.GsMail.gscore_mail.api")

    async def send(*, to: str, subject: str, body: str) -> dict[str, object]:
        calls.append((to, subject, body))
        return {"ok": ok, "message": message}

    mod.__dict__["send"] = send
    return mod


def test_send_resin_special_mail_resolves_store_gsmail_provides() -> None:
    calls: list[tuple[str, str, str]] = []
    fake_api = _make_fake_mail_module(calls, ok=True)
    register_meta_plugin("mail", fake_api, "GsMail")
    try:
        # 商店克隆目录名为 GsMail 时，gscore_mail 别名不存在但 provides=mail 可命中
        assert import_api("gscore_mail") is None
        ok = asyncio.run(_MOD.send_resin_special_mail("100000001@qq.com", "100000001", 190, "180"))
        assert ok is True
        assert len(calls) == 1
        assert calls[0][0] == "100000001@qq.com"
        assert "100000001" in calls[0][1]
    finally:
        unregister_meta_plugin("GsMail")


def test_send_resin_special_mail_handles_missing_and_failure() -> None:
    assert _MOD._resolve_mail_api() is None
    missing_ok = asyncio.run(_MOD.send_resin_special_mail("100000001@qq.com", "100000001", 190, "180"))
    assert missing_ok is False

    calls: list[tuple[str, str, str]] = []
    fail_api = _make_fake_mail_module(calls, ok=False, message="smtp error")
    register_meta_plugin("mail", fail_api, "gscore_mail")
    try:
        fail_ok = asyncio.run(_MOD.send_resin_special_mail("100000001@qq.com", "100000001", 190, "180"))
        assert fail_ok is False
        assert len(calls) == 1
    finally:
        unregister_meta_plugin("gscore_mail")
