from __future__ import annotations

import sys
from pathlib import Path

_RESOLVED = Path(__file__).resolve()
_CORE_ROOT = _RESOLVED.parents[4] if len(_RESOLVED.parents) > 4 else None
_PLUGIN_ROOT = _RESOLVED.parents[1]
_CORE_MIHOYO_ROOT = _PLUGIN_ROOT.parent / "core_mihoyo"
_ROLEINFO = _PLUGIN_ROOT / "GenshinUID" / "genshinuid_roleinfo"
for _path in (_CORE_ROOT, _CORE_MIHOYO_ROOT, _PLUGIN_ROOT, _ROLEINFO):
    if _path is not None and _path.is_dir() and str(_path) not in sys.path:
        sys.path.insert(0, str(_path))
