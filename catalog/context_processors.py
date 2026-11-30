from .models import (
    BaiVietKyThuat,
    CauHinhCuaHang,
    CauHoiLienHe,
    TrinhDuyetTruyCap,
)


def store_and_visitor_data(request):
    if not getattr(request, "is_public_site_page", False):
        return {}

    visitor_count = TrinhDuyetTruyCap.objects.count()
    if request.is_new_visitor:
        visitor_count += 1

    return {
        "cau_hinh_cua_hang": CauHinhCuaHang.objects.filter(pk=1).first(),
        "tong_khach_truy_cap": visitor_count,
        "danh_muc_ky_thuat": list(
            BaiVietKyThuat.objects.filter(
                trang_thai=BaiVietKyThuat.TrangThai.DA_DANG
            )
            .exclude(danh_muc="")
            .values_list("danh_muc", flat=True)
            .distinct()
            .order_by("danh_muc")
        ),
    }


def management_permissions(request):
    user = request.user
    if not user.is_authenticated:
        return {}
    return {
        "can_view_sanpham": user.has_perm("catalog.view_sanpham"),
        "can_add_sanpham": user.has_perm("catalog.add_sanpham"),
        "can_change_cover": user.has_perm("catalog.change_cauhinhcuahang"),
        "can_view_baivietkythuat": user.has_perm("catalog.view_baivietkythuat"),
        "can_add_baivietkythuat": user.has_perm("catalog.add_baivietkythuat"),
        "can_view_cauhoilienhe": user.has_perm("catalog.view_cauhoilienhe"),
        "new_inquiry_count": (
            CauHoiLienHe.objects.filter(
                trang_thai=CauHoiLienHe.TrangThai.MOI
            ).count()
            if user.has_perm("catalog.view_cauhoilienhe")
            else 0
        ),
    }
