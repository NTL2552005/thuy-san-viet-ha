
import os
import re
import uuid
from pathlib import PurePosixPath
from urllib.request import urlopen

import cloudinary
import cloudinary.api
import cloudinary.exceptions
import cloudinary.uploader

from django.core.files.base import ContentFile
from django.core.files.storage import Storage
from django.core.exceptions import ImproperlyConfigured, SuspiciousFileOperation


CLOUDINARY_MEDIA_FOLDER = "thuy-san-viet-ha"


class CloudinaryMediaStorage(Storage):
    """Lưu ảnh tải lên Django Admin trên Cloudinary."""

    def __init__(self):
        cloud_name = os.environ.get("CLOUDINARY_CLOUD_NAME")
        api_key = os.environ.get("CLOUDINARY_API_KEY")
        api_secret = os.environ.get("CLOUDINARY_API_SECRET")

        if not all([cloud_name, api_key, api_secret]):
            raise ImproperlyConfigured(
                "Chưa cấu hình đủ thông tin Cloudinary."
            )

        cloudinary.config(
            cloud_name=cloud_name,
            api_key=api_key,
            api_secret=api_secret,
            secure=True,
        )

    def _save(self, name, content):
        name = str(name).replace("\\", "/")
        if not name or name.startswith("/") or ".." in name.split("/"):
            raise SuspiciousFileOperation("Tên tệp tải lên không hợp lệ.")

        original_path = PurePosixPath(name)
        folder = original_path.parent

        if str(folder) == ".":
            folder = PurePosixPath("uploads")

        public_id = str(
            PurePosixPath(CLOUDINARY_MEDIA_FOLDER)
            / folder
            / f"{original_path.stem}-{uuid.uuid4().hex[:12]}"
        )

        content.seek(0)

        result = cloudinary.uploader.upload(
            content,
            public_id=public_id,
            overwrite=False,
            resource_type="image",
        )

        uploaded_public_id = result.get("public_id")
        uploaded_format = result.get("format")
        if not uploaded_public_id or not uploaded_format:
            raise IOError("Cloudinary trả về thông tin ảnh tải lên không hợp lệ.")

        return f"{uploaded_public_id}.{uploaded_format}"

    def _open(self, name, mode="rb"):
        with urlopen(self.url(name), timeout=30) as response:
            return ContentFile(response.read(), name=name)

    @staticmethod
    def _public_id(name):
        normalized_name = str(name).replace("\\", "/")
        if (
            not normalized_name
            or normalized_name.startswith("/")
            or ".." in normalized_name.split("/")
        ):
            raise SuspiciousFileOperation("Tên tệp Cloudinary không hợp lệ.")

        path = PurePosixPath(normalized_name)
        if (
            len(path.parts) < 2
            or path.parts[0] != CLOUDINARY_MEDIA_FOLDER
        ):
            return None

        file_stem = path.name.rsplit(".", 1)[0]
        if not re.fullmatch(r".+-[0-9a-f]{12}", file_stem):
            return None

        return str(path.with_name(file_stem))

    def url(self, name):
        normalized_name = str(name).replace("\\", "/")
        path = PurePosixPath(normalized_name)
        public_id = (
            str(path.with_name(path.name.rsplit(".", 1)[0]))
            if "." in path.name
            else normalized_name
        )
        return cloudinary.CloudinaryImage(public_id).build_url(
            secure=True
        )

    def exists(self, name):
        public_id = self._public_id(name)
        if public_id is None:
            return False

        try:
            cloudinary.api.resource(public_id, resource_type="image")
        except cloudinary.exceptions.NotFound:
            return False
        return True

    def delete(self, name):
        public_id = self._public_id(name)
        if public_id is None:
            raise SuspiciousFileOperation(
                "Chỉ có thể xóa ảnh thuộc thư mục Cloudinary của website."
            )

        cloudinary.uploader.destroy(
            public_id,
            resource_type="image",
        )

    def size(self, name):
        public_id = self._public_id(name)
        if public_id is None:
            raise SuspiciousFileOperation(
                "Tệp không thuộc thư mục Cloudinary của website."
            )

        result = cloudinary.api.resource(public_id, resource_type="image")
        return result["bytes"]
