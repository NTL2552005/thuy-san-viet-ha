import uuid

from django.core import signing
from django.urls import Resolver404, resolve

from .models import TrinhDuyetTruyCap

VISITOR_COOKIE_NAME = "viet_ha_visitor"
VISITOR_COOKIE_AGE = 60 * 60 * 24 * 365
VISITOR_COOKIE_SALT = "catalog.visitor-browser.v1"
PUBLIC_VIEW_NAMES = {
    "trang_chu",
    "danh_sach_san_pham",
    "chi_tiet_san_pham",
    "gioi_thieu",
    "ky_thuat",
    "chi_tiet_ky_thuat",
    "lien_he",
}


class VisitorCounterMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.is_public_site_page = False
        request.is_new_visitor = False
        request.visitor_id = None

        try:
            match = resolve(request.path_info)
        except Resolver404:
            match = None
        if match and match.namespace == "catalog" and match.url_name in PUBLIC_VIEW_NAMES:
            request.is_public_site_page = True
            if request.method == "GET":
                request.visitor_id = self._get_visitor_id(request)
                request.is_new_visitor = not TrinhDuyetTruyCap.objects.filter(
                    ma_an_danh=request.visitor_id
                ).exists()

        response = self.get_response(request)

        if (
            request.is_public_site_page
            and request.method == "GET"
            and response.status_code == 200
            and response.get("Content-Type", "").split(";", 1)[0] == "text/html"
        ):
            _, created = TrinhDuyetTruyCap.objects.get_or_create(
                ma_an_danh=request.visitor_id
            )
            if created or request.visitor_cookie_invalid:
                response.set_cookie(
                    VISITOR_COOKIE_NAME,
                    signing.dumps(
                        str(request.visitor_id),
                        salt=VISITOR_COOKIE_SALT,
                    ),
                    max_age=VISITOR_COOKIE_AGE,
                    httponly=True,
                    secure=request.is_secure(),
                    samesite="Lax",
                    path="/",
                )

        return response

    @staticmethod
    def _get_visitor_id(request):
        request.visitor_cookie_invalid = False
        signed_cookie = request.COOKIES.get(VISITOR_COOKIE_NAME)
        if signed_cookie:
            try:
                return uuid.UUID(
                    signing.loads(
                        signed_cookie,
                        salt=VISITOR_COOKIE_SALT,
                        max_age=VISITOR_COOKIE_AGE,
                    )
                )
            except (signing.BadSignature, ValueError, TypeError):
                request.visitor_cookie_invalid = True
        else:
            request.visitor_cookie_invalid = True
        return uuid.uuid4()
