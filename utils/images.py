"""Validasi & pemrosesan foto: batasi tipe/ukuran, hapus EXIF (privasi lokasi), kecilkan, simpan JPEG."""
import io

from PIL import Image, ImageOps, UnidentifiedImageError

from config import ALLOWED_IMAGE_EXT, MAX_IMAGE_MB

MAX_SIDE = 1280


def prepare_image(filename: str, data: bytes) -> bytes:
    """Mengembalikan bytes JPEG siap upload, atau raise ValueError dengan pesan ramah pengguna."""
    ext = (filename or "").rsplit(".", 1)[-1].lower()
    if ext not in ALLOWED_IMAGE_EXT:
        raise ValueError(f"Format foto harus {', '.join(ALLOWED_IMAGE_EXT)}.")
    if len(data) > MAX_IMAGE_MB * 1024 * 1024:
        raise ValueError(f"Ukuran foto maksimal {MAX_IMAGE_MB} MB.")
    try:
        Image.open(io.BytesIO(data)).verify()          # cek bahwa isi file benar-benar gambar
        img = Image.open(io.BytesIO(data))
        img = ImageOps.exif_transpose(img).convert("RGB")
    except (UnidentifiedImageError, OSError, SyntaxError):
        raise ValueError("File bukan gambar yang valid.")
    img.thumbnail((MAX_SIDE, MAX_SIDE))
    out = io.BytesIO()
    img.save(out, format="JPEG", quality=85, optimize=True)
    return out.getvalue()
