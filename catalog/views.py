from django.contrib import messages
from django.contrib.auth.decorators import permission_required
from django.core.paginator import Paginator
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_http_methods

from .forms import (
    BaiVietKyThuatQuanTriForm,
    CauHinhAnhBiaForm,
    CauHoiLienHeForm,
    CauHoiLienHeStatusForm,
    SanPhamQuanTriForm,
    ThongTinCuaHangQuanTriForm,
)
from .decorators import staff_required
from .models import (
    BaiVietKyThuat,
    CauHinhCuaHang,
    CauHoiLienHe,
    SanPham,
)


def trang_chu(request):
    san_pham_moi = SanPham.objects.filter(
        trang_thai=SanPham.TrangThai.DA_DANG
    )[:4]
    bai_viet_moi = BaiVietKyThuat.objects.filter(
        trang_thai=BaiVietKyThuat.TrangThai.DA_DANG
    )[:4]
    return render(
        request,
        "index.html",
        {"san_pham_moi": san_pham_moi, "bai_viet_moi": bai_viet_moi},
    )


def danh_sach_san_pham(request):
    san_pham = SanPham.objects.filter(
        trang_thai=SanPham.TrangThai.DA_DANG
    ).order_by("-thoi_diem_tao", "-pk")
    page_obj = Paginator(san_pham, 8).get_page(request.GET.get("page"))
    return render(request, "san-pham.html", {"san_pham": page_obj.object_list, "page_obj": page_obj})


def chi_tiet_san_pham(request, slug):
    san_pham = get_object_or_404(
        SanPham,
        slug=slug,
        trang_thai=SanPham.TrangThai.DA_DANG,
    )
    return render(request, "chi-tiet-san-pham.html", {"san_pham": san_pham})


def ky_thuat(request):
    danh_muc = request.GET.get("danh_muc", "").strip()
    bai_viet = BaiVietKyThuat.objects.filter(
        trang_thai=BaiVietKyThuat.TrangThai.DA_DANG
    )
    if danh_muc:
        bai_viet = bai_viet.filter(danh_muc=danh_muc)
    bai_viet = bai_viet.order_by("-ngay_dang", "-ngay_cap_nhat")
    page_obj = Paginator(bai_viet, 8).get_page(request.GET.get("page"))
    return render(
        request,
        "ky-thuat.html",
        {
            "bai_viet": page_obj.object_list,
            "page_obj": page_obj,
            "danh_muc_dang_chon": danh_muc,
        },
    )


def chi_tiet_ky_thuat(request, slug):
    bai_viet = get_object_or_404(
        BaiVietKyThuat,
        slug=slug,
        trang_thai=BaiVietKyThuat.TrangThai.DA_DANG,
    )
    san_pham_da_dang = SanPham.objects.filter(
        trang_thai=SanPham.TrangThai.DA_DANG
    ).order_by("-thoi_diem_tao", "-pk")[:4]
    return render(
        request,
        "chi-tiet-ky-thuat.html",
        {"bai_viet": bai_viet, "san_pham_da_dang": san_pham_da_dang},
    )


def gioi_thieu(request):
    return render(request, "gioi-thieu.html")


@require_http_methods(["GET", "POST"])
def lien_he(request):
    if request.method == "POST":
        form = CauHoiLienHeForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Đã gửi câu hỏi")
            return redirect("catalog:lien_he")
    else:
        form = CauHoiLienHeForm()
    return render(request, "lien-he.html", {"form": form})


@staff_required
def quan_tri_tong_quan(request):
    can_quan_ly_san_pham = request.user.has_perm("catalog.view_sanpham")
    can_quan_ly_bai_viet = request.user.has_perm("catalog.view_baivietkythuat")
    can_xem_cau_hoi = request.user.has_perm("catalog.view_cauhoilienhe")
    return render(
        request,
        "management/dashboard.html",
        {
            "san_pham_count": SanPham.objects.count() if can_quan_ly_san_pham else None,
            "san_pham_da_dang_count": (
                SanPham.objects.filter(
                    trang_thai=SanPham.TrangThai.DA_DANG
                ).count()
                if can_quan_ly_san_pham
                else None
            ),
            "bai_viet_count": (
                BaiVietKyThuat.objects.count() if can_quan_ly_bai_viet else None
            ),
            "bai_viet_da_dang_count": (
                BaiVietKyThuat.objects.filter(
                    trang_thai=BaiVietKyThuat.TrangThai.DA_DANG
                ).count()
                if can_quan_ly_bai_viet
                else None
            ),
            "can_quan_ly_san_pham": can_quan_ly_san_pham,
            "can_quan_ly_bai_viet": can_quan_ly_bai_viet,
            "can_xem_cau_hoi": can_xem_cau_hoi,
            "cau_hoi_count": (
                CauHoiLienHe.objects.count() if can_xem_cau_hoi else None
            ),
            "cau_hoi_moi_count": (
                CauHoiLienHe.objects.filter(
                    trang_thai=CauHoiLienHe.TrangThai.MOI
                ).count()
                if can_xem_cau_hoi
                else None
            ),
        },
    )


@staff_required
@permission_required(
    "catalog.view_sanpham",
    login_url="catalog:quan_tri_dang_nhap",
    raise_exception=True,
)
def quan_tri_danh_sach_san_pham(request):
    trang_thai = request.GET.get("trang_thai", "")
    san_pham = SanPham.objects.all()
    if trang_thai in SanPham.TrangThai.values:
        san_pham = san_pham.filter(trang_thai=trang_thai)
    san_pham = san_pham.order_by("-thoi_diem_cap_nhat", "-pk")
    page_obj = Paginator(san_pham, 8).get_page(request.GET.get("page"))
    return render(
        request,
        "management/content-list.html",
        {
            "items": page_obj.object_list,
            "page_obj": page_obj,
            "content_type": "product",
            "page_title": "Quản lý sản phẩm",
            "create_url": "catalog:quan_tri_tao_san_pham",
            "edit_url": "catalog:quan_tri_sua_san_pham",
            "delete_url": "catalog:quan_tri_xoa_san_pham",
            "status_filter": trang_thai,
            "can_add": request.user.has_perm("catalog.add_sanpham"),
            "can_change": request.user.has_perm("catalog.change_sanpham"),
            "can_delete": request.user.has_perm("catalog.delete_sanpham"),
        },
    )


@staff_required
@permission_required(
    "catalog.add_sanpham",
    login_url="catalog:quan_tri_dang_nhap",
    raise_exception=True,
)
@require_http_methods(["GET", "POST"])
def quan_tri_tao_san_pham(request):
    return _quan_tri_form(
        request,
        SanPhamQuanTriForm,
        "management/content-form.html",
        "Thêm sản phẩm",
        "catalog:quan_tri_danh_sach_san_pham",
    )


@staff_required
@permission_required(
    "catalog.change_sanpham",
    login_url="catalog:quan_tri_dang_nhap",
    raise_exception=True,
)
@require_http_methods(["GET", "POST"])
def quan_tri_sua_san_pham(request, pk):
    item = get_object_or_404(SanPham, pk=pk)
    return _quan_tri_form(
        request,
        SanPhamQuanTriForm,
        "management/content-form.html",
        "Chỉnh sửa sản phẩm",
        "catalog:quan_tri_danh_sach_san_pham",
        item,
    )


@staff_required
@permission_required(
    "catalog.delete_sanpham",
    login_url="catalog:quan_tri_dang_nhap",
    raise_exception=True,
)
@require_http_methods(["GET", "POST"])
def quan_tri_xoa_san_pham(request, pk):
    return _quan_tri_xoa(
        request,
        get_object_or_404(SanPham, pk=pk),
        "catalog:quan_tri_danh_sach_san_pham",
        "Xóa sản phẩm",
    )


@staff_required
@permission_required(
    "catalog.view_baivietkythuat",
    login_url="catalog:quan_tri_dang_nhap",
    raise_exception=True,
)
def quan_tri_danh_sach_bai_viet(request):
    trang_thai = request.GET.get("trang_thai", "")
    bai_viet = BaiVietKyThuat.objects.all()
    if trang_thai in BaiVietKyThuat.TrangThai.values:
        bai_viet = bai_viet.filter(trang_thai=trang_thai)
    bai_viet = bai_viet.order_by("-ngay_cap_nhat", "-pk")
    page_obj = Paginator(bai_viet, 8).get_page(request.GET.get("page"))
    return render(
        request,
        "management/content-list.html",
        {
            "items": page_obj.object_list,
            "page_obj": page_obj,
            "content_type": "article",
            "page_title": "Quản lý bài viết kỹ thuật",
            "create_url": "catalog:quan_tri_tao_bai_viet",
            "edit_url": "catalog:quan_tri_sua_bai_viet",
            "delete_url": "catalog:quan_tri_xoa_bai_viet",
            "status_filter": trang_thai,
            "can_add": request.user.has_perm("catalog.add_baivietkythuat"),
            "can_change": request.user.has_perm("catalog.change_baivietkythuat"),
            "can_delete": request.user.has_perm("catalog.delete_baivietkythuat"),
        },
    )


@staff_required
@permission_required(
    "catalog.add_baivietkythuat",
    login_url="catalog:quan_tri_dang_nhap",
    raise_exception=True,
)
@require_http_methods(["GET", "POST"])
def quan_tri_tao_bai_viet(request):
    return _quan_tri_form(
        request,
        BaiVietKyThuatQuanTriForm,
        "management/content-form.html",
        "Thêm bài viết kỹ thuật",
        "catalog:quan_tri_danh_sach_bai_viet",
    )


@staff_required
@permission_required(
    "catalog.change_baivietkythuat",
    login_url="catalog:quan_tri_dang_nhap",
    raise_exception=True,
)
@require_http_methods(["GET", "POST"])
def quan_tri_sua_bai_viet(request, pk):
    item = get_object_or_404(BaiVietKyThuat, pk=pk)
    return _quan_tri_form(
        request,
        BaiVietKyThuatQuanTriForm,
        "management/content-form.html",
        "Chỉnh sửa bài viết kỹ thuật",
        "catalog:quan_tri_danh_sach_bai_viet",
        item,
    )


@staff_required
@permission_required(
    "catalog.delete_baivietkythuat",
    login_url="catalog:quan_tri_dang_nhap",
    raise_exception=True,
)
@require_http_methods(["GET", "POST"])
def quan_tri_xoa_bai_viet(request, pk):
    return _quan_tri_xoa(
        request,
        get_object_or_404(BaiVietKyThuat, pk=pk),
        "catalog:quan_tri_danh_sach_bai_viet",
        "Xóa bài viết kỹ thuật",
    )


@staff_required
@permission_required(
    "catalog.view_cauhoilienhe",
    login_url="catalog:quan_tri_dang_nhap",
    raise_exception=True,
)
def quan_tri_hop_thu(request):
    trang_thai = request.GET.get("trang_thai", "")
    cau_hoi = CauHoiLienHe.objects.all()
    if trang_thai in CauHoiLienHe.TrangThai.values:
        cau_hoi = cau_hoi.filter(trang_thai=trang_thai)
    return render(
        request,
        "management/inquiry-list.html",
        {
            "cau_hoi": cau_hoi,
            "page_title": "Tin nhắn liên hệ",
            "status_filter": trang_thai,
        },
    )


@staff_required
@permission_required(
    "catalog.view_cauhoilienhe",
    login_url="catalog:quan_tri_dang_nhap",
    raise_exception=True,
)
@require_GET
def quan_tri_chi_tiet_cau_hoi(request, pk):
    cau_hoi = get_object_or_404(CauHoiLienHe, pk=pk)
    return render(
        request,
        "management/inquiry-detail.html",
        {
            "cau_hoi": cau_hoi,
            "page_title": "Chi tiết câu hỏi",
            "status_form": CauHoiLienHeStatusForm(instance=cau_hoi),
            "can_change_inquiry": request.user.has_perm(
                "catalog.change_cauhoilienhe"
            ),
        },
    )


@staff_required
@permission_required(
    "catalog.change_cauhoilienhe",
    login_url="catalog:quan_tri_dang_nhap",
    raise_exception=True,
)
@require_http_methods(["POST"])
def quan_tri_cap_nhat_trang_thai_cau_hoi(request, pk):
    cau_hoi = get_object_or_404(CauHoiLienHe, pk=pk)
    form = CauHoiLienHeStatusForm(request.POST, instance=cau_hoi)
    if not form.is_valid():
        raise PermissionDenied("Trạng thái xử lý không hợp lệ.")
    form.save()
    messages.success(request, "Đã cập nhật trạng thái câu hỏi.")
    return redirect("catalog:quan_tri_chi_tiet_cau_hoi", pk=pk)


@staff_required
@permission_required(
    "catalog.change_cauhinhcuahang",
    login_url="catalog:quan_tri_dang_nhap",
    raise_exception=True,
)
@require_http_methods(["GET", "POST"])
def quan_tri_anh_bia(request):
    cau_hinh, _ = CauHinhCuaHang.objects.get_or_create(pk=1)
    form = CauHinhAnhBiaForm(
        request.POST or None,
        request.FILES or None,
        instance=cau_hinh,
    )
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Đã cập nhật ảnh bìa website.")
        return redirect("catalog:quan_tri_anh_bia")
    return render(
        request,
        "management/cover-image-form.html",
        {"form": form, "page_title": "Ảnh bìa website"},
    )


@staff_required
@permission_required(
    "catalog.change_cauhinhcuahang",
    login_url="catalog:quan_tri_dang_nhap",
    raise_exception=True,
)
@require_http_methods(["GET", "POST"])
def quan_tri_thong_tin_cua_hang(request):
    cau_hinh, _ = CauHinhCuaHang.objects.get_or_create(pk=1)
    form = ThongTinCuaHangQuanTriForm(
        request.POST or None,
        instance=cau_hinh,
    )
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Đã cập nhật thông tin cửa hàng.")
        return redirect("catalog:quan_tri_thong_tin_cua_hang")
    return render(
        request,
        "management/content-form.html",
        {
            "form": form,
            "page_title": "Thông tin cửa hàng",
            "cancel_url": "catalog:quan_tri_tong_quan",
        },
    )


def _quan_tri_form(request, form_class, template, title, success_url, item=None):
    form = form_class(request.POST or None, request.FILES or None, instance=item)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Đã lưu nội dung.")
        return redirect(success_url)
    return render(
        request,
        template,
        {
            "form": form,
            "page_title": title,
            "item": item,
            "cancel_url": success_url,
        },
    )


def _quan_tri_xoa(request, item, success_url, title):
    if request.method == "POST":
        item.delete()
        messages.success(request, "Đã xóa nội dung.")
        return redirect(success_url)
    return render(
        request,
        "management/content-delete.html",
        {"item": item, "page_title": title, "cancel_url": success_url},
    )
