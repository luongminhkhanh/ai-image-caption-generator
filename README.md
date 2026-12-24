# AI Image Caption Generator

Hệ thống tự động mô tả nội dung hình ảnh bằng trí tuệ nhân tạo. Người dùng tải ảnh lên, hệ thống
sinh ra câu mô tả bằng tiếng Việt (hoặc tiếng Anh).

## Cách hệ thống hoạt động

```
Ảnh đầu vào            Người dùng tải ảnh JPG / PNG                     (app.py, static/app.js)
      ↓
Tiền xử lý ảnh         Kiểm tra định dạng, xoay EXIF, chuyển RGB,       (pipeline/preprocessing.py)
                       resize, chuẩn hóa mean/std → tensor 3x384x384
      ↓
Image Captioning       BLIP sinh câu mô tả tiếng Anh:                   (pipeline/captioner.py)
                        - câu chính (beam search)
                        - câu hậu cảnh (prompt "in the background,")
                        - các câu thay thế (nucleus sampling)
      ↓
Xử lý ngôn ngữ         Dịch Anh → Việt bằng VietAI/envit5-translation   (pipeline/translator.py)
      ↓
Kết quả mô tả ảnh      Đoạn mô tả + các câu thay thế + thời gian từng bước
```

## Cấu trúc thư mục

```
config.py              Cấu hình (mô hình, kích thước ảnh, thư mục cache trên ổ D)
pipeline/              Các bước xử lý
app.py                 Web server Flask (giao diện + API /api/caption)
cli.py                 Chạy từ dòng lệnh
templates/, static/    Giao diện web
samples/               Ảnh mẫu (trên GitHub để trống: tự thêm ảnh JPG/PNG của bạn)
models/                Mô hình tải về từ Hugging Face (tự tạo)
venv/, .python/        Môi trường Python (nằm trên ổ D)
```

## Cài đặt (đã cài sẵn trong thư mục này)

```bat
uv python install 3.12 --install-dir D:\thigiacmaytinh\.python
uv venv venv --python 3.12 --managed-python
uv pip install --python venv\Scripts\python.exe torch --index-url https://download.pytorch.org/whl/cpu
uv pip install --python venv\Scripts\python.exe -r requirements.txt
```

## Sử dụng

**Giao diện web:** chạy `run.bat` rồi mở http://127.0.0.1:5000

**Dòng lệnh:**
```bat
venv\Scripts\python cli.py samples\bear.jpg
venv\Scripts\python cli.py anh.png --lang en --alternatives 0
```

**API:**
```bat
curl -F image=@samples/bear.jpg -F language=vi http://127.0.0.1:5000/api/caption
```

## Đổi mô hình

Đặt biến môi trường trước khi chạy:

| Biến | Mặc định | Ghi chú |
|---|---|---|
| `CAPTION_MODEL` | `Salesforce/blip-image-captioning-base` | `...-large` mô tả tốt hơn nhưng cần thêm khoảng 2 GB RAM |
| `TRANSLATION_MODEL` | `VietAI/envit5-translation` | `Helsinki-NLP/opus-mt-en-vi` nhẹ hơn |
| `CPU_DTYPE` | `bfloat16` | `float32` chính xác hơn một chút nhưng tốn gấp đôi RAM |

## Tài liệu mô hình

Xem [docs/MODEL.md](docs/MODEL.md): kiến trúc, số tham số và cách vận hành của BLIP-base và envit5.
