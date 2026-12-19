"""Image preparation helpers (Pillow only)."""

import base64
import io

from PIL import Image, ImageOps

from config import IMAGE_JPEG_QUALITY, IMAGE_MAX_SIZE


def image_bytes_to_base64(image_bytes: bytes) -> tuple[str, str]:
    """Convert raw image bytes to a base64 UTF-8 JPEG string.

    Steps: open -> fix EXIF rotation -> RGB -> shrink to max 640x640 -> JPEG q80.

    Returns (base64_string, error_message). On success error_message == "".
    On failure base64_string == "" and error_message explains why.
    Never raises.
    """
    if not image_bytes:
        return "", "No image data received."

    try:
        with Image.open(io.BytesIO(image_bytes)) as img:
            img.load()
            try:
                img = ImageOps.exif_transpose(img)
            except Exception:
                pass
            img = img.convert("RGB")
            img.thumbnail(IMAGE_MAX_SIZE)
            buffer = io.BytesIO()
            img.save(buffer, format="JPEG", quality=IMAGE_JPEG_QUALITY, optimize=True)
        encoded = base64.b64encode(buffer.getvalue()).decode("utf-8")
        if not encoded:
            return "", "Image conversion produced empty data."
        return encoded, ""
    except Exception:
        return "", "Could not read this image. Please upload a clear JPG or PNG photo."
