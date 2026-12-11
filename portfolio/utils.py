import ipaddress
from django.http import JsonResponse


def get_client_ip(group, request) -> str:
    """Extract and validate client IP behind Vercel/reverse proxy headers."""
    forwarded = request.META.get('HTTP_X_FORWARDED_FOR', '')
    candidates = [part.strip() for part in forwarded.split(',') if part.strip()]
    if request.META.get('REMOTE_ADDR'):
        candidates.append(request.META['REMOTE_ADDR'].strip())

    for raw_ip in candidates:
        try:
            return str(ipaddress.ip_address(raw_ip))
        except ValueError:
            continue
    return '0.0.0.0'


def problem_detail_response(
    request,
    *,
    status: int,
    title: str,
    detail: str,
    problem_type: str = 'about:blank',
    errors: dict | None = None,
) -> JsonResponse:
    """Build a standardized RFC 7807 Problem Details JSON response."""
    payload: dict = {
        'type': problem_type,
        'title': title,
        'status': status,
        'detail': detail,
        'instance': request.path,
    }
    if errors is not None:
        payload['errors'] = errors
    return JsonResponse(payload, status=status, content_type='application/problem+json')
