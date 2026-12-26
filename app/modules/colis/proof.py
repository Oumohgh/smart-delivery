from io import BytesIO
from pathlib import PurePath

from fastapi import HTTPException
from PIL import Image, UnidentifiedImageError

MAX_PROOF_BYTES = 5 * 1024 * 1024
FILE_TYPES = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".pdf": "application/pdf",
}
DOWNLOAD_EXTENSIONS = {"image/jpeg": "jpg", "image/png": "png", "application/pdf": "pdf"}


def validate_proof(filename: str, content_type: str | None, content: bytes) -> str:
    if len(content) > MAX_PROOF_BYTES:
        raise HTTPException(413, "La preuve ne doit pas dépasser 5 Mio.")
    media_type = FILE_TYPES.get(PurePath(filename).suffix.lower())
    if not media_type or content_type not in (media_type, "application/octet-stream"):
        raise HTTPException(415, "Formats acceptés : JPEG, PNG et PDF.")

    if media_type == "application/pdf":
        if content.startswith(b"%PDF-") and content.rstrip().endswith(b"%%EOF"):
            return media_type
    else:
        try:
            with Image.open(BytesIO(content), formats=["JPEG", "PNG"]) as image:
                if image.width * image.height <= 25_000_000 and Image.MIME[image.format] == media_type:
                    image.verify()
                    return media_type
        except (OSError, UnidentifiedImageError, Image.DecompressionBombError, SyntaxError, ValueError):
            pass

    raise HTTPException(422, "Le contenu du fichier ne correspond pas au format annoncé.")
