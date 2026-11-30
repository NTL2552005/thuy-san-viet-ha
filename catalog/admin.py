from django.contrib import admin

from .models import (
    BaiVietKyThuat,
    CauHoiLienHe,
    CauHinhCuaHang,
    SanPham,
)


@admin.register(SanPham)
class SanPhamAdmin(admin.ModelAdmin):
    list_display = ("ten", "danh_muc", "trang_thai", "thoi_diem_cap_nhat")
    list_filter = ("trang_thai",)
    search_fields = ("ten",)
    prepopulated_fields = {"slug": ("ten",)}
    fieldsets = (
        ("Thông tin sản phẩm", {
            "fields": ("ten", "slug", "danh_muc", "mo_ta_ngan", "anh_dai_dien"),
        }),
        ("Chi tiết sản phẩm", {
            "fields": ("thanh_phan", "quy_cach", "cong_dung", "cach_dung"),
        }),
        ("Xuất bản", {
            "fields": ("trang_thai",),
        }),
        ("Thời gian", {
            "fields": ("thoi_diem_tao", "thoi_diem_cap_nhat"),
        }),
    )
    readonly_fields = ("thoi_diem_tao", "thoi_diem_cap_nhat")


@admin.register(BaiVietKyThuat)
class BaiVietKyThuatAdmin(admin.ModelAdmin):
    list_display = ("tieu_de", "danh_muc", "ngay_dang", "trang_thai", "ngay_cap_nhat")
    list_filter = ("trang_thai", "danh_muc")
    search_fields = ("tieu_de",)
    prepopulated_fields = {"slug": ("tieu_de",)}
    fieldsets = (
        ("Thông tin bài viết", {
            "fields": ("tieu_de", "slug", "danh_muc", "mo_ta_ngan", "anh_bia"),
        }),
        ("Nội dung", {
            "fields": ("noi_dung",),
        }),
        ("Xuất bản", {
            "fields": ("ngay_dang", "trang_thai", "ngay_cap_nhat"),
        }),
    )
    readonly_fields = ("ngay_cap_nhat",)


@admin.register(CauHoiLienHe)
class CauHoiLienHeAdmin(admin.ModelAdmin):
    list_display = (
        "ho_ten",
        "so_dien_thoai",
        "email",
        "trang_thai",
        "thoi_diem_gui",
    )
    list_filter = ("trang_thai",)
    search_fields = ("ho_ten", "so_dien_thoai", "email")
    readonly_fields = ("thoi_diem_gui",)
    fields = (
        "ho_ten",
        "so_dien_thoai",
        "email",
        "noi_dung",
        "trang_thai",
        "thoi_diem_gui",
    )


@admin.register(CauHinhCuaHang)
class CauHinhCuaHangAdmin(admin.ModelAdmin):
    fields = (
        "dia_chi",
        "so_dien_thoai",
        "email",
        "gio_lam_viec",
        "lien_ket_zalo",
        "gioi_thieu_tieu_de",
        "gioi_thieu_noi_dung",
        "anh_bia_trang_chu",
        "anh_bia_trang_noi_dung",
    )

    def has_add_permission(self, request):
        return not CauHinhCuaHang.objects.exists() and super().has_add_permission(request)


admin.site.site_header = "Quản trị Thủy sản Việt Hà"
admin.site.site_title = "Quản trị Thủy sản Việt Hà"
admin.site.index_title = "Quản lý nội dung website"
