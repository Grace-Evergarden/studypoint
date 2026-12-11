from sqlalchemy import MetaData, create_engine
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.pool import NullPool

from app.config import Settings


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention={
        "ix": "ix_%(column_0_label)s",
        "uq": "uq_%(table_name)s_%(column_0_name)s",
        "ck": "ck_%(table_name)s_%(constraint_name)s",
        "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
        "pk": "pk_%(table_name)s",
    })


def database_engine(settings: Settings, *, dedicated: bool = False):
    options = {"poolclass": NullPool} if dedicated else {"pool_timeout": 3}
    return create_engine(
        settings.database_url.get_secret_value(),
        connect_args={"connect_timeout": 3, "options": "-c statement_timeout=5000 -c timezone=UTC"},
        hide_parameters=True,
        **options,
    )
