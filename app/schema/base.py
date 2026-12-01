from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.sql.elements import quoted_name


DATABASE_SCHEMA = quoted_name("safeAi", quote=True)


class Base(DeclarativeBase):
    pass
