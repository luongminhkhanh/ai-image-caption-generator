"""Vẽ các hình minh họa cho báo cáo (sơ đồ kiến trúc, luồng dữ liệu, kết quả)."""
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figures")
ROOT = os.path.dirname(HERE)
FONT = r"C:\Windows\Fonts\arial.ttf"
FONT_B = r"C:\Windows\Fonts\arialbd.ttf"

INK = (23, 26, 34)
MUTED = (78, 85, 102)
LINE = (120, 128, 140)
BOX = (244, 242, 237)
ACCENT = (78, 161, 255)
ACCENT_BG = (222, 236, 255)
DIP_BG = (232, 245, 233)
DIP_LINE = (76, 150, 90)


def font(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, size)


def text_center(d, cx, y, text, f, fill=INK):
    w = d.textlength(text, font=f)
    d.text((cx - w / 2, y), text, font=f, fill=fill)


def box(d, x, y, w, h, title, lines, fill=BOX, outline=LINE, width=3, tag=None, tag_color=MUTED):
    d.rounded_rectangle((x, y, x + w, y + h), radius=22, fill=fill, outline=outline, width=width)
    cy = y + 26
    if tag:
        text_center(d, x + w / 2, cy, tag, font(24, True), tag_color)
        cy += 40
    text_center(d, x + w / 2, cy, title, font(32, True))
    cy += 52
    for ln in lines:
        text_center(d, x + w / 2, cy, ln, font(25), MUTED)
        cy += 34


def arrow(d, x1, y1, x2, y2, color=LINE, width=4, head=16):
    d.line((x1, y1, x2, y2), fill=color, width=width)
    if x1 == x2:  # thẳng đứng
        s = 1 if y2 > y1 else -1
        d.polygon([(x2, y2), (x2 - head * 0.7, y2 - s * head), (x2 + head * 0.7, y2 - s * head)], fill=color)
    else:
        s = 1 if x2 > x1 else -1
        d.polygon([(x2, y2), (x2 - s * head, y2 - head * 0.7), (x2 - s * head, y2 + head * 0.7)], fill=color)


def architecture():
    W, H = 2400, 530
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    text_center(d, W / 2, 24, "Kiến trúc tổng quan: chuỗi biến đổi DIP và hai mô hình AI", font(34, True))
    bw, bh, gap, y = 330, 250, 64, 120
    x0 = (W - (6 * bw + 5 * gap)) / 2
    items = [
        ("Ảnh đầu vào", ["JPG / PNG", "≤ 10 MB", "tải lên qua web"], BOX, LINE, "ĐẦU VÀO", MUTED),
        ("Tiền xử lý", ["Xoay EXIF, RGB", "Resize Lanczos", "Chuẩn hóa mean/std"], DIP_BG, DIP_LINE, "DIP", DIP_LINE),
        ("BLIP", ["ViT mã hóa ảnh", "Decoder sinh câu", "3 chiến lược sinh"], ACCENT_BG, ACCENT, "MÔ HÌNH AI 1", ACCENT),
        ("Hậu xử lý", ["Lọc từ nhiễu", "Bỏ câu trùng lặp", "Ghép câu hậu cảnh"], BOX, LINE, "HẬU XỬ LÝ", MUTED),
        ("Dịch Anh → Việt", ["envit5 (T5)", "Dịch theo lô", "Beam search 4"], ACCENT_BG, ACCENT, "MÔ HÌNH AI 2", ACCENT),
        ("Ứng dụng web", ["Flask + API JSON", "Giao diện 5 bước", "CLI xử lý lô"], BOX, LINE, "ỨNG DỤNG", MUTED),
    ]
    for i, (t, ls, fill, ol, tag, tc) in enumerate(items):
        x = x0 + i * (bw + gap)
        box(d, x, y, bw, bh, t, ls, fill=fill, outline=ol, tag=tag, tag_color=tc)
        if i < 5:
            arrow(d, x + bw + 8, y + bh / 2, x + bw + gap - 8, y + bh / 2)
    text_center(d, W / 2, y + bh + 50,
                "Mỗi khối là một module Python riêng: preprocessing.py · captioner.py · translator.py · app.py",
                font(26), MUTED)
    img.save(os.path.join(OUT, "fig_architecture.png"))


def dataflow():
    W, H = 1800, 1500
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    text_center(d, W / 2, 24, "Luồng dữ liệu của một yêu cầu mô tả ảnh", font(34, True))
    bw, bh, x = 620, 130, 180
    steps = [
        ("Trình duyệt (static/app.js)", "Người dùng chọn ảnh, ngôn ngữ"),
        ("Web server (app.py)", "Kiểm tra đuôi file, tham số"),
        ("Tiền xử lý (preprocessing.py)", "Kiểm tra định dạng, EXIF, RGB, resize"),
        ("Sinh câu (captioner.py)", "BLIP: câu chính, hậu cảnh, thay thế"),
        ("Dịch (translator.py)", "envit5: Anh → Việt"),
        ("Tổng hợp (pipeline.py)", "Ghép kết quả + thời gian từng bước"),
    ]
    edges = [
        "HTTP POST multipart: image, language, alternatives",
        "bytes ảnh",
        "PIL.Image RGB ≤ 512 px  (tensor 3×384×384)",
        "dict: câu tiếng Anh (main, background, alternatives)",
        "list[str]: câu tiếng Việt",
    ]
    y0, step = 110, 225
    for i, (t, s) in enumerate(steps):
        y = y0 + i * step
        fill, ol = (ACCENT_BG, ACCENT) if i in (3, 4) else ((DIP_BG, DIP_LINE) if i == 2 else (BOX, LINE))
        d.rounded_rectangle((x, y, x + bw, y + bh), radius=20, fill=fill, outline=ol, width=3)
        d.text((x + 30, y + 26), t, font=font(30, True), fill=INK)
        d.text((x + 30, y + 76), s, font=font(25), fill=MUTED)
        if i < len(steps) - 1:
            arrow(d, x + bw / 2, y + bh + 6, x + bw / 2, y + step - 6)
            d.text((x + bw / 2 + 28, y + bh + 30), edges[i], font=font(25), fill=MUTED)
    # trả kết quả về trình duyệt
    yl = y0 + 5 * step + bh / 2
    yt = y0 + bh / 2
    xr = x + bw + 380
    d.line((x + bw, yl, xr, yl), fill=ACCENT, width=4)
    d.line((xr, yl, xr, yt), fill=ACCENT, width=4)
    arrow(d, xr, yt, x + bw + 8, yt, color=ACCENT)
    d.text((xr + 24, (yl + yt) / 2 - 60), "JSON:", font=font(26, True), fill=ACCENT)
    for k, ln in enumerate(["description", "result.english / .vietnamese", "steps[5] + ms", "image_info, total_ms"]):
        d.text((xr + 24, (yl + yt) / 2 - 20 + k * 36), ln, font=font(24), fill=MUTED)
    img.save(os.path.join(OUT, "fig_dataflow.png"))


def bear_result():
    src = Image.open(os.path.join(ROOT, "samples", "bear.jpg")).convert("RGB")
    src.thumbnail((1600, 1600))
    W = src.width
    pad = 36
    lines = [
        ("Đầu ra (tiếng Việt):", True, INK),
        ("Một con gấu nâu ngồi trên một cái cây chết. Phía sau là một ngọn núi.", False, INK),
        ("Câu gốc của BLIP:", True, INK),
        ("A brown bear sitting on top of a dead tree. In the background is a mountain.", False, MUTED),
    ]
    H = src.height + pad * 2 + 4 * 50
    img = Image.new("RGB", (W, H), "white")
    img.paste(src, (0, 0))
    d = ImageDraw.Draw(img)
    y = src.height + pad
    for t, b, c in lines:
        d.text((pad, y), t, font=font(32, b), fill=c)
        y += 50
    img.save(os.path.join(OUT, "fig_bear_result.jpg"), quality=88)


def main():
    os.makedirs(OUT, exist_ok=True)
    architecture()
    dataflow()
    bear_result()
    print("ok:", os.listdir(OUT))


if __name__ == "__main__":
    main()
