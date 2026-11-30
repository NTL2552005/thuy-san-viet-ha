from django.urls import path
from django.contrib.auth import views as auth_views

from . import views

app_name = "catalog"

urlpatterns = [
    path(
        "quan-tri/dang-nhap/",
        auth_views.LoginView.as_view(
            template_name="management/login.html",
            redirect_authenticated_user=True,
        ),
        name="quan_tri_dang_nhap",
    ),
    path(
        "quan-tri/dang-xuat/",
        auth_views.LogoutView.as_view(next_page="catalog:quan_tri_dang_nhap"),
        name="quan_tri_dang_xuat",
    ),
    path("quan-tri/", views.quan_tri_tong_quan, name="quan_tri_tong_quan"),
    path(
        "quan-tri/anh-bia/",
        views.quan_tri_anh_bia,
        name="quan_tri_anh_bia",
    ),
    path(
        "quan-tri/thong-tin-cua-hang/",
        views.quan_tri_thong_tin_cua_hang,
        name="quan_tri_thong_tin_cua_hang",
    ),
    path(
        "quan-tri/san-pham/",
        views.quan_tri_danh_sach_san_pham,
        name="quan_tri_danh_sach_san_pham",
    ),
    path(
        "quan-tri/san-pham/them/",
        views.quan_tri_tao_san_pham,
        name="quan_tri_tao_san_pham",
    ),
    path(
        "quan-tri/san-pham/<int:pk>/sua/",
        views.quan_tri_sua_san_pham,
        name="quan_tri_sua_san_pham",
    ),
    path(
        "quan-tri/san-pham/<int:pk>/xoa/",
        views.quan_tri_xoa_san_pham,
        name="quan_tri_xoa_san_pham",
    ),
    path(
        "quan-tri/bai-viet/",
        views.quan_tri_danh_sach_bai_viet,
        name="quan_tri_danh_sach_bai_viet",
    ),
    path(
        "quan-tri/bai-viet/them/",
        views.quan_tri_tao_bai_viet,
        name="quan_tri_tao_bai_viet",
    ),
    path(
        "quan-tri/bai-viet/<int:pk>/sua/",
        views.quan_tri_sua_bai_viet,
        name="quan_tri_sua_bai_viet",
    ),
    path(
        "quan-tri/bai-viet/<int:pk>/xoa/",
        views.quan_tri_xoa_bai_viet,
        name="quan_tri_xoa_bai_viet",
    ),
    path(
        "quan-tri/tin-nhan/",
        views.quan_tri_hop_thu,
        name="quan_tri_hop_thu",
    ),
    path(
        "quan-tri/tin-nhan/<int:pk>/",
        views.quan_tri_chi_tiet_cau_hoi,
        name="quan_tri_chi_tiet_cau_hoi",
    ),
    path(
        "quan-tri/tin-nhan/<int:pk>/trang-thai/",
        views.quan_tri_cap_nhat_trang_thai_cau_hoi,
        name="quan_tri_cap_nhat_trang_thai_cau_hoi",
    ),
    path("", views.trang_chu, name="trang_chu"),
    path("san-pham/", views.danh_sach_san_pham, name="danh_sach_san_pham"),
    path("san-pham/<slug:slug>/", views.chi_tiet_san_pham, name="chi_tiet_san_pham"),
    path("ky-thuat/", views.ky_thuat, name="ky_thuat"),
    path("ky-thuat/<slug:slug>/", views.chi_tiet_ky_thuat, name="chi_tiet_ky_thuat"),
    path("gioi-thieu/", views.gioi_thieu, name="gioi_thieu"),
    path("lien-he/", views.lien_he, name="lien_he"),
]
