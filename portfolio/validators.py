import os
from django.core.exceptions import ValidationError

SAFE_IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}
SAFE_DOCUMENT_EXTENSIONS = {'pdf', 'doc', 'docx'}
SAFE_CERTIFICATE_EXTENSIONS = {'pdf', 'jpg', 'jpeg', 'png', 'webp'}

MAX_IMAGE_BYTES = 5 * 1024 * 1024  # 5 MB
MAX_ICON_BYTES = 2 * 1024 * 1024   # 2 MB
MAX_DOC_BYTES = 10 * 1024 * 1024   # 10 MB


def _validate_file_size(file_obj, max_bytes: int, label: str) -> None:
    if not file_obj or getattr(file_obj, '_committed', True):
        return
    size = getattr(file_obj, 'size', 0) or 0
    if size > max_bytes:
        max_mb = max_bytes // (1024 * 1024)
        raise ValidationError(f'Ukuran {label} tidak boleh melebihi {max_mb} MB.')


def validate_image_file_size(file_obj) -> None:
    _validate_file_size(file_obj, MAX_IMAGE_BYTES, 'gambar')


def validate_icon_file_size(file_obj) -> None:
    _validate_file_size(file_obj, MAX_ICON_BYTES, 'ikon')


def validate_document_file_size(file_obj) -> None:
    _validate_file_size(file_obj, MAX_DOC_BYTES, 'dokumen')


def _validate_upload(file_obj, allowed_extensions: set[str], max_bytes: int, label: str) -> None:
    """Validate extension and byte size on newly uploaded files while allowing extensionless Cloudinary public IDs."""
    if not file_obj or getattr(file_obj, '_committed', True):
        return

    filename = os.path.basename(getattr(file_obj, 'name', '') or '')
    ext = filename.rsplit('.', 1)[-1].lower() if '.' in filename else ''
    if ext not in allowed_extensions:
        allowed_str = ', '.join(sorted(allowed_extensions))
        raise ValidationError(
            f'Ekstensi berkas "{ext}" tidak diizinkan untuk {label}. Ekstensi yang diizinkan: {allowed_str}.'
        )

    _validate_file_size(file_obj, max_bytes, label)


def validate_safe_image_upload(file_obj) -> None:
    _validate_upload(file_obj, SAFE_IMAGE_EXTENSIONS, MAX_IMAGE_BYTES, 'gambar')


def validate_safe_icon_upload(file_obj) -> None:
    _validate_upload(file_obj, SAFE_IMAGE_EXTENSIONS, MAX_ICON_BYTES, 'ikon')


def validate_safe_document_upload(file_obj) -> None:
    _validate_upload(file_obj, SAFE_DOCUMENT_EXTENSIONS, MAX_DOC_BYTES, 'dokumen')


def validate_safe_certificate_upload(file_obj) -> None:
    _validate_upload(file_obj, SAFE_CERTIFICATE_EXTENSIONS, MAX_DOC_BYTES, 'sertifikat')
