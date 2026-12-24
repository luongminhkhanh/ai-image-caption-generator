"""Cấu hình chung cho hệ thống AI Image Caption Generator."""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Mọi dữ liệu (mô hình, cache, file tạm) đều nằm trong thư mục dự án trên ổ D.
# Phải đặt trước khi import transformers.
_TMP_DIR = os.path.join(BASE_DIR, "tmp")
os.makedirs(_TMP_DIR, exist_ok=True)
os.environ["HF_HOME"] = os.path.join(BASE_DIR, "models")
os.environ["TMP"] = os.environ["TEMP"] = os.environ["TMPDIR"] = _TMP_DIR
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
import tempfile  # noqa: E402
tempfile.tempdir = _TMP_DIR

# --- Mô hình Image Captioning (BLIP) ---
# "Salesforce/blip-image-captioning-base"  : ~1 GB, nhẹ, hợp máy ít RAM (mặc định).
# "Salesforce/blip-image-captioning-large" : ~1.9 GB, mô tả tốt hơn, cần nhiều RAM hơn.
CAPTION_MODEL = os.getenv("CAPTION_MODEL", "Salesforce/blip-image-captioning-base")

# Kiểu dữ liệu khi chạy trên CPU: "bfloat16" tốn một nửa RAM so với "float32".
CPU_DTYPE = os.getenv("CPU_DTYPE", "bfloat16")

# --- Mô hình dịch Anh -> Việt ---
# "VietAI/envit5-translation" (chất lượng tốt) hoặc "Helsinki-NLP/opus-mt-en-vi" (nhẹ hơn).
TRANSLATION_MODEL = os.getenv("TRANSLATION_MODEL", "VietAI/envit5-translation")

# --- Tiền xử lý ảnh ---
ALLOWED_FORMATS = {"JPEG", "PNG"}          # định dạng ảnh chấp nhận
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png"}
MAX_FILE_SIZE_MB = 10
MAX_IMAGE_SIDE = 512                       # cạnh dài nhất sau khi resize (BLIP dùng 384x384)

# --- Sinh câu mô tả ---
MAX_NEW_TOKENS = 40
NUM_BEAMS = 5
NUM_ALTERNATIVES = 3                       # số câu mô tả thay thế (sampling)
BACKGROUND_PROMPT = "in the background,"   # prompt có điều kiện để mô tả hậu cảnh

# --- Web server ---
HOST = os.getenv("HOST", "127.0.0.1")
PORT = int(os.getenv("PORT", "5000"))
