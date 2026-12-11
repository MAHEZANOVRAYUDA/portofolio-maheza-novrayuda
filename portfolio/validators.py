from django.core.exceptions import ValidationError

SAFE_IMAGE_EXTENSIONS = ['png', 'jpg', 'jpeg', 'webp']
SAFE_DOCUMENT_EXTENSIONS = ['pdf', 'doc', 'docx']
SAFE_CERTIFICATE_EXTENSIONS = ['pdf', 'jpg', 'jpeg', 'png', 'webp']

MAX_IMAGE_BYTES = 5 * 1024 * 1024  # 5 MB
MAX_ICON_BYTES = 2 * 1024 * 1024   # 2 MB
MAX_DOC_BYTES = 10 * 1024 * 1024   # 10 MB


def _validate_file_size(file_obj, max_bytes: int, label: str) -> None:
    if file_obj and getattr(file_obj, 'size', 0) > max_bytes:
        max_mb = max_bytes // (1024 * 1024)
        raise ValidationError(f'Ukuran {label} tidak boleh melebihi {max_mb} MB.')


def validate_image_file_size(file_obj) -> None:
    _validate_file_size(file_obj, MAX_IMAGE_BYTES, 'gambar')


def validate_icon_file_size(file_obj) -> None:
    _validate_file_size(file_obj, MAX_ICON_BYTES, 'ikon')


def validate_document_file_size(file_obj) -> None:
    _validate_file_size(file_obj, MAX_DOC_BYTES, 'dokumen')
