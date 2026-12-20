import logging
import re
from io import BytesIO
from pathlib import Path
from typing import BinaryIO
from uuid import uuid4

from PIL import Image
from pypdf import PdfReader
from pypdf.errors import PyPdfError

from .exceptions import PreuveInvalide

logger = logging.getLogger(__name__)


def file_extension(content: bytes) -> str:
    try:
        if content.startswith(b"%PDF-"):
            pdf = PdfReader(BytesIO(content), strict=True)
            if not pdf.is_encrypted and len(pdf.pages) > 0:
                return "pdf"
        else:
            with Image.open(BytesIO(content), formats=("JPEG", "PNG")) as image:
                image.verify()
            with Image.open(BytesIO(content), formats=("JPEG", "PNG")) as image:
                image.load()
                return "jpg" if image.format == "JPEG" else "png"
    except (OSError, ValueError, SyntaxError, PyPdfError, Image.DecompressionBombError) as exc:
        raise PreuveInvalide("Preuve JPEG, PNG ou PDF invalide") from exc
    raise PreuveInvalide("Preuve JPEG, PNG ou PDF invalide")


class PreuveStorage:
    def __init__(self, directory: Path, max_size: int):
        self.directory = directory
        self.max_size = max_size

    def save(self, stream: BinaryIO) -> str:
        content = stream.read(self.max_size + 1)
        if not content or len(content) > self.max_size:
            raise PreuveInvalide("La preuve doit être non vide et respecter la limite de 5 Mo")
        extension = file_extension(content)
        key = f"{uuid4().hex}.{extension}"
        self.directory.mkdir(parents=True, exist_ok=True)
        try:
            with (self.directory / key).open("xb") as output:
                output.write(content)
        except FileExistsError:
            raise
        except OSError:
            self.remove(key)
            raise
        return key

    def remove(self, key: str | None) -> None:
        if key is None or not re.fullmatch(r"[0-9a-f]{32}\.(jpg|png|pdf)", key):
            return
        try:
            (self.directory / key).unlink(missing_ok=True)
        except OSError:
            logger.exception("Échec du nettoyage d'une preuve de livraison")
