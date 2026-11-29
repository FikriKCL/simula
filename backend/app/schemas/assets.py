import re
from typing import Annotated

from pydantic import AfterValidator, HttpUrl, TypeAdapter

_RELATIVE = re.compile(r"/(uploads|static)/[A-Za-z0-9._/-]+")
_http = TypeAdapter(HttpUrl)


def _asset(value: str) -> str:
    # Relative path keeps assets working on any host; absolute http(s) stays for external files.
    value = value.strip()
    if _RELATIVE.fullmatch(value) and ".." not in value:
        return value
    return str(_http.validate_python(value))


AssetUrl = Annotated[str, AfterValidator(_asset)]
