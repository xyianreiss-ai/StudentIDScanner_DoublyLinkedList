import os
import uuid

from PIL import Image, ImageOps, UnidentifiedImageError

ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}
MAX_SIDE = 600


class PhotoError(Exception):
    pass


def save_photo(file_storage, folder):
    """Validate the upload is a real image, shrink it, store it as JPEG. Returns the file name."""
    try:
        img = Image.open(file_storage.stream)
        if img.format not in ALLOWED_FORMATS:
            raise PhotoError("Photo must be a JPG, PNG or WEBP image.")
        img.load()
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
        raise PhotoError("That file is not a valid image.")
    img = ImageOps.exif_transpose(img).convert("RGB")
    img.thumbnail((MAX_SIDE, MAX_SIDE))
    filename = uuid.uuid4().hex + ".jpg"
    img.save(os.path.join(folder, filename), "JPEG", quality=85)
    return filename


def delete_photo(filename, folder):
    if filename:
        try:
            os.remove(os.path.join(folder, filename))
        except OSError:
            pass
