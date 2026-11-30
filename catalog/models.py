import uuid

from django.db import models
from django.utils import timezone


class SanPham(models.Model):
    class TrangThai(models.TextChoices):
        BAN_NHAP = "draft", "Bản nháp"
        DA_DANG = "published", "Đã đăng"

    ten = models.CharField("Tên sản phẩm", max_length=200)
    slug = models.SlugField("Đường dẫn", max_length=220, unique=True)
    danh_muc = models.CharField("Danh mục", max_length=120)
    mo_ta_ngan = models.TextField("Mô tả ngắn", blank=True)
    anh_dai_dien = models.ImageField(
        "Ảnh đại diện",
        upload_to="san-pham/",
        blank=True,
    )
    thanh_phan = models.TextField("Thành phần", blank=True)
    quy_cach = models.CharField("Quy cách", max_length=200, blank=True)
    cong_dung = models.TextField("Công dụng", blank=True)
    cach_dung = models.TextField("Cách dùng", blank=True)
    trang_thai = models.CharField(
        "Trạng thái",
        max_length=12,
        choices=TrangThai.choices,
        default=TrangThai.BAN_NHAP,
    )
    thoi_diem_tao = models.DateTimeField("Thời điểm tạo", auto_now_add=True)
    thoi_diem_cap_nhat = models.DateTimeField("Thời điểm cập nhật", auto_now=True)

    class Meta:
        ordering = ["-thoi_diem_tao"]
        verbose_name = "sản phẩm"
        verbose_name_plural = "sản phẩm"

    def __str__(self):
        return self.ten


class BaiVietKyThuat(models.Model):
    class TrangThai(models.TextChoices):
        BAN_NHAP = "draft", "Bản nháp"
        DA_DANG = "published", "Đã đăng"

    tieu_de = models.CharField("Tiêu đề", max_length=220)
    slug = models.SlugField("Đường dẫn", max_length=240, unique=True)
    danh_muc = models.CharField("Danh mục", max_length=120)
    mo_ta_ngan = models.TextField("Mô tả ngắn", blank=True)
    noi_dung = models.TextField("Nội dung", blank=True)
    anh_bia = models.ImageField(
        "Ảnh bìa",
        upload_to="bai-viet-ky-thuat/",
        blank=True,
    )
    trang_thai = models.CharField(
        "Trạng thái",
        max_length=12,
        choices=TrangThai.choices,
        default=TrangThai.BAN_NHAP,
    )
    ngay_dang = models.DateField(
        "Ngày đăng",
        default=timezone.localdate,
        blank=True,
        help_text="Ngày hiển thị của bài viết trên website.",
    )
    ngay_cap_nhat = models.DateTimeField("Ngày cập nhật", auto_now=True)

    class Meta:
        ordering = ["-ngay_cap_nhat"]
        verbose_name = "bài viết kỹ thuật"
        verbose_name_plural = "bài viết kỹ thuật"

    def __str__(self):
        return self.tieu_de


class CauHoiLienHe(models.Model):
    class TrangThai(models.TextChoices):
        MOI = "new", "Mới"
        DANG_XU_LY = "processing", "Đang xử lý"
        DA_PHAN_HOI = "replied", "Đã phản hồi"

    ho_ten = models.CharField("Họ và tên", max_length=200)
    so_dien_thoai = models.CharField(
        "Số điện thoại",
        max_length=30,
        blank=True,
    )
    email = models.EmailField("Email", max_length=254, blank=True)
    noi_dung = models.TextField("Nội dung câu hỏi")
    trang_thai = models.CharField(
        "Trạng thái xử lý",
        max_length=12,
        choices=TrangThai.choices,
        default=TrangThai.MOI,
    )
    thoi_diem_gui = models.DateTimeField("Thời điểm gửi", auto_now_add=True)

    class Meta:
        ordering = ["-thoi_diem_gui"]
        verbose_name = "câu hỏi liên hệ"
        verbose_name_plural = "câu hỏi liên hệ"

    def __str__(self):
        return f"{self.ho_ten} — {self.thoi_diem_gui:%Y-%m-%d %H:%M}"


class CauHinhCuaHang(models.Model):
    dia_chi = models.CharField("Địa chỉ", max_length=255, blank=True)
    so_dien_thoai = models.CharField("Số điện thoại", max_length=30, blank=True)
    email = models.EmailField("Email", max_length=254, blank=True)
    gio_lam_viec = models.CharField("Giờ làm việc", max_length=255, blank=True)
    cau_khau_hieu = models.CharField(
        "Dòng khẩu hiệu nhỏ",
        max_length=255,
        blank=True,
        default="Đồng hành cùng người nuôi tôm",
    )
    tieu_de_trang_chu = models.CharField(
        "Tiêu đề trang chủ",
        max_length=255,
        blank=True,
        default="Giải pháp thủy sản cho ao nuôi khỏe.",
    )
    mo_ta_trang_chu = models.CharField(
        "Mô tả trang chủ",
        max_length=500,
        blank=True,
        default="Sản phẩm thiết thực và kiến thức kỹ thuật giúp bạn chăm sóc ao nuôi tự tin hơn.",
    )
    gioi_thieu_tieu_de = models.CharField(
        "Tiêu đề phần giới thiệu",
        max_length=255,
        blank=True,
        default="Giải pháp thủy sản bền vững",
    )
    gioi_thieu_noi_dung = models.TextField(
        "Nội dung giới thiệu",
        blank=True,
        default="Thủy sản Việt Hà cung cấp sản phẩm và kiến thức kỹ thuật thực tế, đồng hành cùng người nuôi trong từng giai đoạn chăm sóc ao nuôi.",
    )
    lien_ket_zalo = models.URLField(
        "Liên kết Zalo",
        blank=True,
        help_text="Ví dụ: https://zalo.me/0971976000",
    )
    anh_bia_trang_chu = models.ImageField(
        "Ảnh bìa trang chủ",
        upload_to="anh-bia/",
        blank=True,
    )
    anh_bia_trang_noi_dung = models.ImageField(
        "Ảnh bìa trang nội dung",
        upload_to="anh-bia/",
        blank=True,
        help_text="Dùng cho trang Sản phẩm, Kỹ thuật và Liên hệ.",
    )

    class Meta:
        verbose_name = "cấu hình cửa hàng"
        verbose_name_plural = "cấu hình cửa hàng"

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    def __str__(self):
        return "Thông tin cửa hàng"


class TrinhDuyetTruyCap(models.Model):
    ma_an_danh = models.UUIDField(
        "Mã trình duyệt ẩn danh",
        default=uuid.uuid4,
        unique=True,
        editable=False,
    )
    thoi_diem_dau_tien = models.DateTimeField(
        "Thời điểm truy cập đầu tiên",
        auto_now_add=True,
    )

    class Meta:
        ordering = ["-thoi_diem_dau_tien"]
        verbose_name = "trình duyệt truy cập"
        verbose_name_plural = "trình duyệt truy cập"

    def __str__(self):
        return str(self.ma_an_danh)
