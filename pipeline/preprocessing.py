"""Bước 2 - Tiền xử lý ảnh: kiểm tra định dạng, chuyển đổi, resize, chuẩn hóa."""
import io
from dataclasses import dataclass, field

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

import config

# Giá trị mean/std mà BLIP (ViT) dùng để chuẩn hóa ảnh (giống CLIP).
BLIP_MEAN = np.array([0.48145466, 0.4578275, 0.40821073], dtype=np.float32)
BLIP_STD = np.array([0.26862954, 0.26130258, 0.27577711], dtype=np.float32)
BLIP_INPUT_SIZE = 384


class PreprocessError(ValueError):
    """Ảnh đầu vào không hợp lệ."""


@dataclass
class PreprocessResult:
    image: Image.Image                 # ảnh RGB đã resize, sẵn sàng đưa vào mô hình
    info: dict = field(default_factory=dict)


class ImagePreprocessor:
    def __init__(self, max_side: int = config.MAX_IMAGE_SIDE,
                 max_file_mb: float = config.MAX_FILE_SIZE_MB):
        self.max_side = max_side
        self.max_bytes = int(max_file_mb * 1024 * 1024)

    def load(self, data: bytes) -> Image.Image:
        """Đọc và kiểm tra ảnh từ bytes (chỉ chấp nhận JPG / PNG)."""
        if not data:
            raise PreprocessError("File ảnh rỗng.")
        if len(data) > self.max_bytes:
            raise PreprocessError(
                f"Ảnh quá lớn ({len(data) / 1024 / 1024:.1f} MB), "
                f"tối đa {self.max_bytes // 1024 // 1024} MB.")
        try:
            img = Image.open(io.BytesIO(data))
            img.load()
        except (UnidentifiedImageError, OSError) as exc:
            raise PreprocessError("Không đọc được file ảnh.") from exc
        if img.format not in config.ALLOWED_FORMATS:
            raise PreprocessError(
                f"Định dạng {img.format} không được hỗ trợ. Chỉ nhận JPG hoặc PNG.")
        return img

    def process(self, data: bytes) -> PreprocessResult:
        img = self.load(data)
        info = {
            "format": img.format,
            "original_size": list(img.size),
            "original_mode": img.mode,
        }

        # 1. Xoay ảnh theo EXIF (ảnh chụp từ điện thoại thường bị xoay).
        img = ImageOps.exif_transpose(img)

        # 2. Chuyển đổi về RGB (PNG có kênh alpha -> ghép lên nền trắng).
        img = self._to_rgb(img)

        # 3. Resize giữ nguyên tỉ lệ để cạnh dài nhất <= max_side.
        if max(img.size) > self.max_side:
            img.thumbnail((self.max_side, self.max_side), Image.Resampling.LANCZOS)
        info["processed_size"] = list(img.size)
        info["processed_mode"] = img.mode

        # 4. Chuẩn hóa: thống kê của tensor đầu vào mô hình (resize 384x384,
        #    scale về [0,1], trừ mean, chia std). BlipProcessor thực hiện lại
        #    đúng phép biến đổi này khi suy luận.
        tensor = self.normalize(img)
        info["model_input_shape"] = list(tensor.shape)
        info["normalized_mean"] = round(float(tensor.mean()), 4)
        info["normalized_std"] = round(float(tensor.std()), 4)

        return PreprocessResult(image=img, info=info)

    @staticmethod
    def _to_rgb(img: Image.Image) -> Image.Image:
        if img.mode == "RGB":
            return img
        if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
            img = img.convert("RGBA")
            background = Image.new("RGB", img.size, (255, 255, 255))
            background.paste(img, mask=img.split()[-1])
            return background
        return img.convert("RGB")

    @staticmethod
    def normalize(img: Image.Image) -> np.ndarray:
        """Trả về tensor (3, 384, 384) đã chuẩn hóa theo mean/std của BLIP."""
        resized = img.resize((BLIP_INPUT_SIZE, BLIP_INPUT_SIZE), Image.Resampling.BICUBIC)
        arr = np.asarray(resized, dtype=np.float32) / 255.0
        arr = (arr - BLIP_MEAN) / BLIP_STD
        return arr.transpose(2, 0, 1)
