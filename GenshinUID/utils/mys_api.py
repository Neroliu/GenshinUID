from typing import Union

from core_mihoyo.api import _MysApi, get_error_img
from core_mihoyo.mys.models import IndexData

mys_api = _MysApi()


async def get_base_data(uid: str) -> Union[bytes, str, IndexData]:
    # 获取Cookies
    raw_data = await mys_api.get_info(uid, None)
    if isinstance(raw_data, int):
        return await get_error_img(raw_data)
    return raw_data
