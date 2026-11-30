from django import forms
from django.core.validators import RegexValidator
from django.utils.text import slugify
from django.utils import timezone

from .models import BaiVietKyThuat, CauHinhCuaHang, CauHoiLienHe, SanPham


class CauHoiLienHeForm(forms.ModelForm):
    so_dien_thoai = forms.CharField(
        label="Số điện thoại",
        max_length=30,
        required=False,
        validators=[
            RegexValidator(
                regex=r"^(?:0|\+84)(?:[ .-]?\d){9}$",
                message="Số điện thoại chưa đúng định dạng.",
            )
        ],
        widget=forms.TextInput(
            attrs={
                "id": "contact-phone",
                "type": "tel",
                "inputmode": "tel",
                "autocomplete": "tel",
                "aria-describedby": "contact-phone-error",
            }
        ),
    )
    email = forms.EmailField(
        label="Email",
        max_length=254,
        required=False,
        error_messages={"invalid": "Email chưa đúng định dạng."},
        widget=forms.EmailInput(
            attrs={
                "id": "contact-email",
                "autocomplete": "email",
                "aria-describedby": "contact-email-error",
            }
        ),
    )

    class Meta:
        model = CauHoiLienHe
        fields = ("ho_ten", "so_dien_thoai", "email", "noi_dung")
        widgets = {
            "ho_ten": forms.TextInput(
                attrs={
                    "id": "contact-name",
                    "autocomplete": "name",
                    "aria-describedby": "contact-name-error",
                }
            ),
            "noi_dung": forms.Textarea(
                attrs={
                    "id": "contact-message",
                    "rows": 5,
                    "aria-describedby": "contact-message-error",
                }
            ),
        }

    def clean(self):
        cleaned_data = super().clean()
        if (
            not cleaned_data.get("so_dien_thoai")
            and not cleaned_data.get("email")
            and not self.has_error("so_dien_thoai")
            and not self.has_error("email")
        ):
            error = "Vui lòng nhập số điện thoại hoặc email."
            self.add_error("so_dien_thoai", error)
            self.add_error("email", error)
        return cleaned_data


class UniqueSlugModelForm(forms.ModelForm):
    source_field = ""
    slug = forms.SlugField(
        label="Đường dẫn",
        required=False,
        help_text="Có thể để trống để tự tạo từ tên hoặc tiêu đề.",
    )

    def clean_slug(self):
        slug = slugify(self.cleaned_data.get("slug") or "")
        if not slug:
            slug = slugify(self.cleaned_data.get(self.source_field) or "")
        if not slug:
            raise forms.ValidationError("Vui lòng nhập tiêu đề hoặc tên hợp lệ.")

        model = self._meta.model
        base_slug = slug
        suffix = 2
        existing = model.objects.filter(slug=slug)
        if self.instance.pk:
            existing = existing.exclude(pk=self.instance.pk)
        while existing.exists():
            slug = f"{base_slug}-{suffix}"
            suffix += 1
            existing = model.objects.filter(slug=slug)
            if self.instance.pk:
                existing = existing.exclude(pk=self.instance.pk)
        return slug


class SanPhamQuanTriForm(UniqueSlugModelForm):
    source_field = "ten"

    class Meta:
        model = SanPham
        fields = (
            "ten",
            "slug",
            "danh_muc",
            "mo_ta_ngan",
            "anh_dai_dien",
            "thanh_phan",
            "quy_cach",
            "cong_dung",
            "cach_dung",
            "trang_thai",
        )


class BaiVietKyThuatQuanTriForm(UniqueSlugModelForm):
    source_field = "tieu_de"
    ngay_dang = forms.DateField(
        label="Ngày đăng",
        initial=timezone.localdate,
        required=False,
        widget=forms.DateInput(
            format="%Y-%m-%d",
            attrs={"type": "date"},
        ),
    )

    class Meta:
        model = BaiVietKyThuat
        fields = (
            "tieu_de",
            "slug",
            "danh_muc",
            "mo_ta_ngan",
            "anh_bia",
            "noi_dung",
            "ngay_dang",
            "trang_thai",
        )

    def clean_ngay_dang(self):
        return self.cleaned_data.get("ngay_dang") or timezone.localdate()


class CauHoiLienHeStatusForm(forms.ModelForm):
    class Meta:
        model = CauHoiLienHe
        fields = ("trang_thai",)
        labels = {"trang_thai": "Trạng thái xử lý"}


class CauHinhAnhBiaForm(forms.ModelForm):
    class Meta:
        model = CauHinhCuaHang
        fields = ("anh_bia_trang_chu", "anh_bia_trang_noi_dung")
        labels = {
            "anh_bia_trang_chu": "Ảnh bìa trang chủ",
            "anh_bia_trang_noi_dung": "Ảnh bìa trang Sản phẩm / Kỹ thuật / Liên hệ",
        }


class ThongTinCuaHangQuanTriForm(forms.ModelForm):
    class Meta:
        model = CauHinhCuaHang
        fields = (
            "dia_chi",
            "so_dien_thoai",
            "email",
            "gio_lam_viec",
            "lien_ket_zalo",
            "cau_khau_hieu",
            "tieu_de_trang_chu",
            "mo_ta_trang_chu",
            "gioi_thieu_tieu_de",
            "gioi_thieu_noi_dung",
        )
