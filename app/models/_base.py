"""Shared SQLAlchemy model types."""

from sqlalchemy import BigInteger, Integer, text

_ID_TYPE = BigInteger().with_variant(Integer, "sqlite")
_ACTIVE_ROW = text("deleted_at IS NULL")
