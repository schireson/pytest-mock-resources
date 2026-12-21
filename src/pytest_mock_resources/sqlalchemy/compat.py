from typing import Optional

import sqlalchemy
import sqlalchemy.engine.url
from sqlalchemy.orm import declarative_base, DeclarativeMeta
from sqlalchemy.schema import MetaData

version = getattr(sqlalchemy, "__version__", "")

URL = sqlalchemy.engine.url.URL.create

select = sqlalchemy.select


def render_url(url) -> str:
    return url.render_as_string(hide_password=False)


def extract_model_base_metadata(base) -> Optional[sqlalchemy.MetaData]:
    metadata = getattr(base, "metadata", None)
    if isinstance(metadata, MetaData):
        return metadata

    return None


__all__ = [
    "declarative_base",
    "DeclarativeMeta",
    "URL",
    "render_url",
    "select",
    "version",
]
