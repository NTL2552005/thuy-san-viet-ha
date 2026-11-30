from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from PIL import Image

from .models import (
    BaiVietKyThuat,
    CauHoiLienHe,
    CauHinhCuaHang,
    SanPham,
    TrinhDuyetTruyCap,
)


class SanPhamPublicViewsTests(TestCase):
    def setUp(self):
        self.da_dang = SanPham.objects.create(
            ten="Aqua Bio",
            slug="aqua-bio",
            danh_muc="Vi sinh",
            mo_ta_ngan="Sản phẩm kiểm tra hiển thị.",
            cong_dung="Hỗ trợ ao nuôi.",
            cach_dung="Đang cập nhật.",
            trang_thai=SanPham.TrangThai.DA_DANG,
        )
        self.ban_nhap = SanPham.objects.create(
            ten="Sản phẩm nháp",
            slug="san-pham-nhap",
            danh_muc="Vi sinh",
        )

    def test_product_list_shows_only_published_products(self):
        response = self.client.get(reverse("catalog:danh_sach_san_pham"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Aqua Bio")
        self.assertNotContains(response, "Sản phẩm nháp")

    def test_published_product_detail_uses_database_content_and_tabs(self):
        response = self.client.get(
            reverse(
                "catalog:chi_tiet_san_pham",
                kwargs={"slug": self.da_dang.slug},
            )
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Hỗ trợ ao nuôi.")
        self.assertContains(response, "Đang cập nhật.")
        self.assertContains(response, "Thông tin chi tiết")
        self.assertContains(response, "Ứng dụng thực tế")

    def test_draft_product_detail_returns_404(self):
        response = self.client.get(
            reverse(
                "catalog:chi_tiet_san_pham",
                kwargs={"slug": self.ban_nhap.slug},
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_uploaded_product_image_uses_local_media_url(self):
        image_bytes = BytesIO()
        Image.new("RGB", (2, 2), color="teal").save(image_bytes, format="PNG")
        image_bytes.seek(0)

        with TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                self.da_dang.anh_dai_dien.save(
                    "aqua-bio.png",
                    SimpleUploadedFile(
                        "aqua-bio.png",
                        image_bytes.read(),
                        content_type="image/png",
                    ),
                    save=True,
                )
                response = self.client.get(
                    reverse(
                        "catalog:chi_tiet_san_pham",
                        kwargs={"slug": self.da_dang.slug},
                    )
                )

                self.assertContains(response, "/media/san-pham/aqua-bio.png")
                self.assertTrue(
                    Path(media_root, "san-pham", "aqua-bio.png").is_file()
                )


class SanPhamAdminTests(TestCase):
    def test_admin_can_publish_product_to_public_catalog(self):
        admin_user = get_user_model().objects.create_superuser(
            username="catalog-admin",
            email="admin@example.com",
            password="test-password",
        )
        self.client.force_login(admin_user)
        add_url = reverse("admin:catalog_sanpham_add")
        product_data = {
            "ten": "Sản phẩm quản trị",
            "slug": "san-pham-quan-tri",
            "danh_muc": "Vi sinh",
            "mo_ta_ngan": "Mô tả dùng để kiểm tra luồng đăng.",
            "thanh_phan": "",
            "quy_cach": "",
            "cong_dung": "",
            "cach_dung": "",
            "trang_thai": SanPham.TrangThai.BAN_NHAP,
            "_save": "Lưu",
        }

        add_response = self.client.post(add_url, product_data)

        self.assertEqual(add_response.status_code, 302)
        san_pham = SanPham.objects.get(slug="san-pham-quan-tri")
        list_url = reverse("catalog:danh_sach_san_pham")
        self.assertNotContains(self.client.get(list_url), san_pham.ten)

        product_data["trang_thai"] = SanPham.TrangThai.DA_DANG
        change_url = reverse(
            "admin:catalog_sanpham_change",
            args=[san_pham.pk],
        )
        change_response = self.client.post(change_url, product_data)

        self.assertEqual(change_response.status_code, 302)
        self.assertContains(self.client.get(list_url), san_pham.ten)


class BaiVietKyThuatPublicViewsTests(TestCase):
    def setUp(self):
        self.bai_viet = BaiVietKyThuat.objects.create(
            tieu_de="Theo dõi chất lượng nước",
            slug="theo-doi-chat-luong-nuoc",
            danh_muc="Chất lượng nước",
            mo_ta_ngan="Mô tả bài viết.",
            noi_dung="Nội dung đoạn một.\n\nNội dung đoạn hai.",
            trang_thai=BaiVietKyThuat.TrangThai.DA_DANG,
        )
        self.ban_nhap = BaiVietKyThuat.objects.create(
            tieu_de="Bài viết nháp",
            slug="bai-viet-nhap",
            danh_muc="Quản lý ao",
        )
        self.san_pham = SanPham.objects.create(
            ten="Aqua Bio",
            slug="aqua-bio",
            danh_muc="Vi sinh",
            trang_thai=SanPham.TrangThai.DA_DANG,
        )
        self.san_pham_nhap = SanPham.objects.create(
            ten="Sản phẩm nháp",
            slug="san-pham-nhap",
            danh_muc="Vi sinh",
        )

    def test_article_list_shows_only_published_articles(self):
        response = self.client.get(reverse("catalog:ky_thuat"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.bai_viet.tieu_de)
        self.assertNotContains(response, self.ban_nhap.tieu_de)
        self.assertContains(response, "/ky-thuat/theo-doi-chat-luong-nuoc/")

    def test_article_detail_shows_content_and_published_products(self):
        response = self.client.get(
            reverse(
                "catalog:chi_tiet_ky_thuat",
                kwargs={"slug": self.bai_viet.slug},
            )
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.bai_viet.tieu_de)
        self.assertContains(response, "Mô tả bài viết.")
        self.assertContains(response, "Nội dung đoạn một.")
        self.assertContains(response, self.san_pham.ten)
        self.assertNotContains(response, self.san_pham_nhap.ten)

    def test_article_detail_recommends_only_the_four_newest_published_products(self):
        created_products = [
            SanPham.objects.create(
                ten=f"Sản phẩm mới {number}",
                slug=f"san-pham-moi-{number}",
                danh_muc="Vi sinh",
                trang_thai=SanPham.TrangThai.DA_DANG,
            )
            for number in range(1, 6)
        ]

        response = self.client.get(
            reverse(
                "catalog:chi_tiet_ky_thuat",
                kwargs={"slug": self.bai_viet.slug},
            )
        )

        self.assertEqual(response.status_code, 200)
        recommendations = response.context["san_pham_da_dang"]
        self.assertEqual(len(recommendations), 4)
        self.assertEqual(
            [product.pk for product in recommendations],
            [product.pk for product in reversed(created_products[-4:])],
        )
        self.assertNotIn(
            created_products[0].pk,
            [product.pk for product in recommendations],
        )
        self.assertContains(response, "Sản phẩm gợi ý")

    def test_draft_article_detail_returns_404(self):
        response = self.client.get(
            reverse(
                "catalog:chi_tiet_ky_thuat",
                kwargs={"slug": self.ban_nhap.slug},
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_uploaded_cover_uses_local_media_url(self):
        image_bytes = BytesIO()
        Image.new("RGB", (2, 2), color="teal").save(image_bytes, format="PNG")
        image_bytes.seek(0)

        with TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                self.bai_viet.anh_bia.save(
                    "quality-water.png",
                    SimpleUploadedFile(
                        "quality-water.png",
                        image_bytes.read(),
                        content_type="image/png",
                    ),
                    save=True,
                )
                response = self.client.get(
                    reverse(
                        "catalog:chi_tiet_ky_thuat",
                        kwargs={"slug": self.bai_viet.slug},
                    )
                )

                self.assertContains(
                    response,
                    "/media/bai-viet-ky-thuat/quality-water.png",
                )
                self.assertTrue(
                    Path(
                        media_root,
                        "bai-viet-ky-thuat",
                        "quality-water.png",
                    ).is_file()
                )


class BaiVietKyThuatAdminTests(TestCase):
    def test_admin_can_publish_article_to_technique_page(self):
        admin_user = get_user_model().objects.create_superuser(
            username="article-admin",
            email="article-admin@example.com",
            password="test-password",
        )
        self.client.force_login(admin_user)
        article_data = {
            "tieu_de": "Bài viết từ quản trị",
            "slug": "bai-viet-tu-quan-tri",
            "danh_muc": "Chất lượng nước",
            "mo_ta_ngan": "Mô tả kiểm tra luồng đăng bài.",
            "noi_dung": "Nội dung kiểm tra.",
            "trang_thai": BaiVietKyThuat.TrangThai.BAN_NHAP,
            "_save": "Lưu",
        }

        add_response = self.client.post(
            reverse("admin:catalog_baivietkythuat_add"),
            article_data,
        )

        self.assertEqual(add_response.status_code, 302)
        bai_viet = BaiVietKyThuat.objects.get(slug="bai-viet-tu-quan-tri")
        list_url = reverse("catalog:ky_thuat")
        self.assertNotContains(self.client.get(list_url), bai_viet.tieu_de)

        article_data["trang_thai"] = BaiVietKyThuat.TrangThai.DA_DANG
        change_url = reverse(
            "admin:catalog_baivietkythuat_change",
            args=[bai_viet.pk],
        )
        change_response = self.client.post(change_url, article_data)

        self.assertEqual(change_response.status_code, 302)
        self.assertContains(self.client.get(list_url), bai_viet.tieu_de)
        self.assertEqual(
            self.client.get(
                reverse(
                    "catalog:chi_tiet_ky_thuat",
                    kwargs={"slug": bai_viet.slug},
                )
            ).status_code,
            200,
        )


class CauHoiLienHeTests(TestCase):
    def setUp(self):
        self.url = reverse("catalog:lien_he")
        self.valid_data = {
            "ho_ten": "Nguyễn Minh An",
            "so_dien_thoai": "0912345678",
            "email": "",
            "noi_dung": "Tôi muốn được tư vấn sản phẩm.",
        }

    def test_contact_page_renders_csrf_protected_post_form(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'method="post"')
        self.assertContains(response, 'name="csrfmiddlewaretoken"')

    def test_valid_submission_saves_and_redirects_without_resubmitting_on_refresh(self):
        response = self.client.post(self.url, self.valid_data, follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Đã gửi câu hỏi")
        self.assertEqual(CauHoiLienHe.objects.count(), 1)
        question = CauHoiLienHe.objects.get()
        self.assertEqual(question.ho_ten, "Nguyễn Minh An")
        self.assertEqual(question.so_dien_thoai, "0912345678")
        self.assertEqual(question.noi_dung, self.valid_data["noi_dung"])

        self.client.get(self.url)
        self.assertEqual(CauHoiLienHe.objects.count(), 1)

    def test_email_only_is_a_valid_contact_method(self):
        data = {
            **self.valid_data,
            "so_dien_thoai": "",
            "email": "khach@example.com",
        }

        response = self.client.post(self.url, data)

        self.assertRedirects(response, self.url)
        self.assertEqual(CauHoiLienHe.objects.get().email, "khach@example.com")

    def test_missing_required_fields_and_contact_method_show_inline_errors(self):
        data = {
            "ho_ten": "Nguyễn Minh An",
            "so_dien_thoai": "",
            "email": "",
            "noi_dung": "Tôi muốn được tư vấn sản phẩm.",
        }

        response = self.client.post(self.url, data)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Vui lòng nhập số điện thoại hoặc email.")
        self.assertContains(response, 'value="Nguyễn Minh An"')
        self.assertContains(response, "Tôi muốn được tư vấn sản phẩm.")
        self.assertEqual(CauHoiLienHe.objects.count(), 0)

        response = self.client.post(
            self.url,
            {"ho_ten": "", "so_dien_thoai": "", "email": "", "noi_dung": ""},
        )
        self.assertContains(response, "Trường này là bắt buộc.")
        self.assertContains(response, "Vui lòng nhập số điện thoại hoặc email.")
        self.assertEqual(CauHoiLienHe.objects.count(), 0)

    def test_invalid_phone_and_email_formats_are_reported(self):
        for field, value, error in (
            ("so_dien_thoai", "123", "Số điện thoại chưa đúng định dạng."),
            ("email", "not-an-email", "Email chưa đúng định dạng."),
        ):
            with self.subTest(field=field):
                data = {**self.valid_data, "so_dien_thoai": "", "email": ""}
                data[field] = value
                response = self.client.post(self.url, data)

                self.assertEqual(response.status_code, 200)
                self.assertContains(response, error)
                self.assertContains(response, value)
                self.assertEqual(CauHoiLienHe.objects.count(), 0)

    def test_csrf_middleware_rejects_post_without_token(self):
        csrf_client = Client(enforce_csrf_checks=True)

        response = csrf_client.post(self.url, self.valid_data)

        self.assertEqual(response.status_code, 403)


class CauHoiLienHeAdminTests(TestCase):
    def test_admin_can_search_contact_questions_by_name_phone_and_email(self):
        admin_user = get_user_model().objects.create_superuser(
            username="contact-admin",
            email="contact-admin@example.com",
            password="test-password",
        )
        self.client.force_login(admin_user)
        question = CauHoiLienHe.objects.create(
            ho_ten="Khách hàng Việt Hà",
            so_dien_thoai="0912345678",
            email="customer@example.com",
            noi_dung="Câu hỏi cần tư vấn.",
        )
        changelist_url = reverse("admin:catalog_cauhoilienhe_changelist")

        for query in ("Khách hàng Việt Hà", "0912345678", "customer@example.com"):
            with self.subTest(query=query):
                response = self.client.get(changelist_url, {"q": query})
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, question.ho_ten)


class CauHinhCuaHangTests(TestCase):
    def test_contact_and_footer_use_the_same_store_information(self):
        CauHinhCuaHang.objects.create(
            dia_chi="12 Đường Biển Xanh",
            so_dien_thoai="090 123 4567",
            email="viet-ha@example.com",
            gio_lam_viec="08:00–17:00",
        )

        response = self.client.get(reverse("catalog:lien_he"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "12 Đường Biển Xanh", count=2)
        self.assertContains(response, 'href="tel:0901234567"', count=3)
        self.assertContains(response, 'Gọi điện cho Thủy sản Việt Hà')
        self.assertContains(
            response,
            'href="mailto:viet-ha@example.com"',
            count=2,
        )
        self.assertContains(response, "08:00–17:00")

        invalid_post = self.client.post(reverse("catalog:lien_he"), {})
        self.assertEqual(invalid_post.status_code, 200)
        self.assertContains(invalid_post, "12 Đường Biển Xanh", count=2)

    def test_empty_store_information_displays_fallback(self):
        response = self.client.get(reverse("catalog:trang_chu"))

        self.assertContains(response, "Đang cập nhật")

    def test_admin_can_edit_the_single_store_configuration(self):
        config = CauHinhCuaHang.objects.create(dia_chi="Địa chỉ cũ")
        admin_user = get_user_model().objects.create_superuser(
            username="store-admin",
            email="store-admin@example.com",
            password="test-password",
        )
        self.client.force_login(admin_user)

        response = self.client.post(
            reverse("admin:catalog_cauhinhcuahang_change", args=[config.pk]),
            {
                "dia_chi": "Địa chỉ mới",
                "so_dien_thoai": "0912345678",
                "email": "shop@example.com",
                "gio_lam_viec": "08:00–17:00",
                "_save": "Lưu",
            },
        )

        self.assertEqual(response.status_code, 302)
        config.refresh_from_db()
        self.assertEqual(config.pk, 1)
        self.assertEqual(config.dia_chi, "Địa chỉ mới")
        self.assertEqual(config.email, "shop@example.com")
        self.assertEqual(CauHinhCuaHang.objects.count(), 1)


class VisitorCounterTests(TestCase):
    def test_same_browser_is_counted_once_across_public_pages(self):
        home_url = reverse("catalog:trang_chu")
        products_url = reverse("catalog:danh_sach_san_pham")

        first_response = self.client.get(home_url)

        self.assertEqual(first_response.status_code, 200)
        self.assertContains(first_response, "<strong>1</strong>")
        self.assertEqual(TrinhDuyetTruyCap.objects.count(), 1)
        visitor_cookie = first_response.cookies["viet_ha_visitor"]
        self.assertTrue(visitor_cookie["httponly"])
        self.assertEqual(int(visitor_cookie["max-age"]), 60 * 60 * 24 * 365)

        next_response = self.client.get(products_url)

        self.assertEqual(next_response.status_code, 200)
        self.assertContains(next_response, "<strong>1</strong>")
        self.assertEqual(TrinhDuyetTruyCap.objects.count(), 1)

    def test_different_browsers_share_one_sitewide_total(self):
        first_browser = Client()
        second_browser = Client()

        first_browser.get(reverse("catalog:trang_chu"))
        second_response = second_browser.get(reverse("catalog:lien_he"))

        self.assertEqual(TrinhDuyetTruyCap.objects.count(), 2)
        self.assertContains(second_response, "<strong>2</strong>")
        self.assertContains(
            first_browser.get(reverse("catalog:ky_thuat")),
            "<strong>2</strong>",
        )

    def test_failed_or_non_public_requests_do_not_count(self):
        response = self.client.post(reverse("catalog:lien_he"), {})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(TrinhDuyetTruyCap.objects.count(), 0)
        self.assertNotIn("viet_ha_visitor", response.cookies)

        response = self.client.get("/not-a-public-page/")

        self.assertEqual(response.status_code, 404)
        self.assertEqual(TrinhDuyetTruyCap.objects.count(), 0)
        self.assertNotIn("viet_ha_visitor", response.cookies)

        response = self.client.get("/san-pham/not-published/")

        self.assertEqual(response.status_code, 404)
        self.assertEqual(TrinhDuyetTruyCap.objects.count(), 0)
        self.assertNotIn("viet_ha_visitor", response.cookies)


class QuanTriWebsiteTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="content-editor",
            password="editor-password-123",
            is_staff=True,
        )
        permissions = Permission.objects.filter(
            content_type__app_label="catalog",
            codename__in=(
                "view_sanpham",
                "add_sanpham",
                "change_sanpham",
                "delete_sanpham",
                "view_baivietkythuat",
                "add_baivietkythuat",
                "change_baivietkythuat",
                "delete_baivietkythuat",
                "view_cauhoilienhe",
                "change_cauhoilienhe",
            ),
        )
        self.user.user_permissions.set(permissions)

    def test_login_page_and_content_lists_render(self):
        response = self.client.get(reverse("catalog:quan_tri_dang_nhap"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Tên đăng nhập")
        self.assertContains(response, "Mật khẩu")

        self.client.force_login(self.user)
        for route_name, heading in (
            ("catalog:quan_tri_danh_sach_san_pham", "Quản lý sản phẩm"),
            ("catalog:quan_tri_danh_sach_bai_viet", "Quản lý bài viết kỹ thuật"),
        ):
            with self.subTest(route=route_name):
                response = self.client.get(reverse(route_name))
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, heading)

    def test_staff_user_can_log_in_and_open_private_dashboard(self):
        dashboard_url = reverse("catalog:quan_tri_tong_quan")
        response = self.client.get(dashboard_url)

        self.assertRedirects(
            response,
            f"{reverse('catalog:quan_tri_dang_nhap')}?next={dashboard_url}",
        )
        self.assertTrue(
            self.client.login(
                username="content-editor",
                password="editor-password-123",
            )
        )
        response = self.client.get(dashboard_url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Quản lý nội dung website của bạn")
        self.assertContains(response, "Thêm sản phẩm")
        self.assertContains(response, "Viết bài kỹ thuật")
        self.assertContains(response, "Tin nhắn liên hệ")

    def test_staff_user_can_create_and_publish_product(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse("catalog:quan_tri_tao_san_pham"),
            {
                "ten": "Men vi sinh mới",
                "slug": "",
                "danh_muc": "Vi sinh",
                "mo_ta_ngan": "Mô tả sản phẩm.",
                "thanh_phan": "Đang cập nhật",
                "quy_cach": "1 kg",
                "cong_dung": "Hỗ trợ ao nuôi",
                "cach_dung": "Theo hướng dẫn",
                "trang_thai": SanPham.TrangThai.DA_DANG,
            },
        )

        self.assertRedirects(
            response,
            reverse("catalog:quan_tri_danh_sach_san_pham"),
        )
        product = SanPham.objects.get(slug="men-vi-sinh-moi")
        self.assertEqual(product.trang_thai, SanPham.TrangThai.DA_DANG)
        self.assertContains(
            self.client.get(reverse("catalog:quan_tri_danh_sach_san_pham")),
            product.ten,
        )
        self.assertEqual(
            self.client.get(
                reverse("catalog:chi_tiet_san_pham", kwargs={"slug": product.slug})
            ).status_code,
            200,
        )

    def test_staff_user_can_upload_product_image(self):
        image_bytes = BytesIO()
        Image.new("RGB", (2, 2), color="teal").save(image_bytes, format="PNG")

        with TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                self.client.force_login(self.user)
                response = self.client.post(
                    reverse("catalog:quan_tri_tao_san_pham"),
                    {
                        "ten": "Sản phẩm có ảnh",
                        "slug": "",
                        "danh_muc": "Vi sinh",
                        "mo_ta_ngan": "Sản phẩm tải ảnh từ trang quản trị.",
                        "thanh_phan": "",
                        "quy_cach": "",
                        "cong_dung": "",
                        "cach_dung": "",
                        "trang_thai": SanPham.TrangThai.BAN_NHAP,
                        "anh_dai_dien": SimpleUploadedFile(
                            "product.png",
                            image_bytes.getvalue(),
                            content_type="image/png",
                        ),
                    },
                )

                self.assertRedirects(
                    response,
                    reverse("catalog:quan_tri_danh_sach_san_pham"),
                )
                product = SanPham.objects.get(slug="san-pham-co-anh")
                self.assertEqual(product.anh_dai_dien.name, "san-pham/product.png")
                self.assertTrue(
                    Path(media_root, "san-pham", "product.png").is_file()
                )

    def test_staff_user_can_create_and_publish_technical_article(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse("catalog:quan_tri_tao_bai_viet"),
            {
                "tieu_de": "Hướng dẫn theo dõi ao",
                "slug": "",
                "danh_muc": "Quản lý ao",
                "mo_ta_ngan": "Các bước kiểm tra hằng ngày.",
                "noi_dung": "Ghi nhận màu nước và oxy.",
                "trang_thai": BaiVietKyThuat.TrangThai.DA_DANG,
            },
        )

        self.assertRedirects(
            response,
            reverse("catalog:quan_tri_danh_sach_bai_viet"),
        )
        article = BaiVietKyThuat.objects.get(slug="huong-dan-theo-doi-ao")
        self.assertEqual(article.trang_thai, BaiVietKyThuat.TrangThai.DA_DANG)
        self.assertContains(
            self.client.get(reverse("catalog:quan_tri_danh_sach_bai_viet")),
            article.tieu_de,
        )
        self.assertEqual(
            self.client.get(
                reverse("catalog:chi_tiet_ky_thuat", kwargs={"slug": article.slug})
            ).status_code,
            200,
        )

    def test_non_staff_users_cannot_access_dashboard(self):
        ordinary_user = get_user_model().objects.create_user(
            username="ordinary-user",
            password="ordinary-password-123",
        )
        self.client.force_login(ordinary_user)

        response = self.client.get(reverse("catalog:quan_tri_tong_quan"))

        self.assertEqual(response.status_code, 403)

    def test_get_confirmation_does_not_delete_content(self):
        self.client.force_login(self.user)
        product = SanPham.objects.create(
            ten="Cần xác nhận xóa",
            slug="can-xac-nhan-xoa",
            danh_muc="Vi sinh",
        )

        response = self.client.get(
            reverse("catalog:quan_tri_xoa_san_pham", args=[product.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(SanPham.objects.filter(pk=product.pk).exists())
        response = self.client.post(
            reverse("catalog:quan_tri_xoa_san_pham", args=[product.pk])
        )
        self.assertRedirects(
            response,
            reverse("catalog:quan_tri_danh_sach_san_pham"),
        )
        self.assertFalse(SanPham.objects.filter(pk=product.pk).exists())

    def test_staff_user_can_view_and_update_contact_inbox(self):
        self.client.force_login(self.user)
        question = CauHoiLienHe.objects.create(
            ho_ten="Khách hỏi tư vấn",
            so_dien_thoai="0912345678",
            email="khach@example.com",
            noi_dung="Tôi muốn hỏi về cách sử dụng sản phẩm.",
        )

        inbox_response = self.client.get(reverse("catalog:quan_tri_hop_thu"))

        self.assertEqual(inbox_response.status_code, 200)
        self.assertContains(inbox_response, question.ho_ten)
        self.assertContains(inbox_response, "Mới")

        detail_response = self.client.get(
            reverse("catalog:quan_tri_chi_tiet_cau_hoi", args=[question.pk])
        )

        self.assertEqual(detail_response.status_code, 200)
        self.assertContains(detail_response, question.noi_dung)
        self.assertContains(detail_response, 'href="tel:0912345678"')
        self.assertContains(detail_response, 'href="mailto:khach@example.com"')

        update_response = self.client.post(
            reverse(
                "catalog:quan_tri_cap_nhat_trang_thai_cau_hoi",
                args=[question.pk],
            ),
            {"trang_thai": CauHoiLienHe.TrangThai.DA_PHAN_HOI},
        )

        self.assertRedirects(
            update_response,
            reverse("catalog:quan_tri_chi_tiet_cau_hoi", args=[question.pk]),
        )
        question.refresh_from_db()
        self.assertEqual(question.trang_thai, CauHoiLienHe.TrangThai.DA_PHAN_HOI)
        self.assertContains(
            self.client.get(reverse("catalog:quan_tri_hop_thu")),
            "Đã phản hồi",
        )
