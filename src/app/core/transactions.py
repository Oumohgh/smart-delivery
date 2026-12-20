from contextlib import contextmanager

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .exceptions import Conflict, InvalidData


@contextmanager
def write_transaction(
    db: Session,
    *,
    unique_conflict: str = "Valeur déjà utilisée",
    foreign_key_conflict: str = "Une ressource est liée à cette opération",
):
    """Validate one service operation, including writes from other repositories."""
    try:
        yield
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        sqlstate = getattr(exc.orig, "sqlstate", None)
        if sqlstate == "23505":
            raise Conflict(unique_conflict) from exc
        if sqlstate == "23503":
            raise Conflict(foreign_key_conflict) from exc
        if sqlstate in {"23502", "23514"}:
            raise InvalidData("Données incompatibles avec le schéma") from exc
        raise
    except BaseException:
        db.rollback()
        raise
