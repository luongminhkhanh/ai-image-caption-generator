"""Tạo file báo cáo Word (.docx) theo hướng dẫn báo cáo cuối kỳ học phần Computer Vision.

Chạy:  venv\\Scripts\\python report\\build_report.py
Kết quả: report\\BaoCao_AI_Image_Caption_Generator.docx

Phần tô vàng trong file = nội dung sinh viên phải tự điền hoặc tự viết.
"""
import os

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_COLOR_INDEX
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "figures")
OUT = os.path.join(HERE, "BaoCao_AI_Image_Caption_Generator.docx")
FONT = "Times New Roman"

doc = Document()


# ---------------------------------------------------------------- định dạng
def set_font(run_or_style, name=FONT, size=None, bold=None, italic=None, color=None):
    f = run_or_style.font
    f.name = name
    rpr = run_or_style.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for k in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(k), name)
    for k in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if rfonts.get(qn(k)) is not None:
            del rfonts.attrib[qn(k)]
    if size:
        f.size = Pt(size)
    if bold is not None:
        f.bold = bold
    if italic is not None:
        f.italic = italic
    if color is not None:
        f.color.rgb = color


normal = doc.styles["Normal"]
set_font(normal, size=13)
normal.paragraph_format.line_spacing = 1.3
normal.paragraph_format.space_after = Pt(6)

for lvl, size in ((1, 16), (2, 14), (3, 13)):
    st = doc.styles[f"Heading {lvl}"]
    set_font(st, size=size, bold=True, italic=False, color=RGBColor(0, 0, 0))
    st.paragraph_format.space_before = Pt(18 if lvl == 1 else 12)
    st.paragraph_format.space_after = Pt(6)
    st.paragraph_format.keep_with_next = True

sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.top_margin = sec.bottom_margin = Cm(2)
sec.left_margin, sec.right_margin = Cm(3), Cm(2)


def add_field(paragraph, instr, placeholder=""):
    r = paragraph.add_run()
    b = OxmlElement("w:fldChar"); b.set(qn("w:fldCharType"), "begin")
    t = OxmlElement("w:instrText"); t.set(qn("xml:space"), "preserve"); t.text = instr
    s = OxmlElement("w:fldChar"); s.set(qn("w:fldCharType"), "separate")
    r._r.append(b); r._r.append(t); r._r.append(s)
    r2 = paragraph.add_run(placeholder)
    e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "end")
    r2._r.append(e)


def shade(cell, hex_fill):
    tcpr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hex_fill)
    tcpr.append(sh)


# ---------------------------------------------------------------- nội dung
def H(text, lvl=1):
    return doc.add_heading(text, level=lvl)


def add_runs(p, text):
    """Hỗ trợ **đậm** và [[TODO]] (tô vàng) trong một đoạn."""
    import re
    for part in re.split(r"(\*\*.+?\*\*|\[\[.+?\]\])", text):
        if not part:
            continue
        if part.startswith("**"):
            p.add_run(part[2:-2]).bold = True
        elif part.startswith("[["):
            r = p.add_run(part[2:-2])
            r.font.highlight_color = WD_COLOR_INDEX.YELLOW
        else:
            p.add_run(part)


def P(text, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=True):
    p = doc.add_paragraph()
    p.alignment = align
    if indent:
        p.paragraph_format.first_line_indent = Cm(1)
    add_runs(p, text)
    return p


def bullets(items, style="List Bullet"):
    for it in items:
        p = doc.add_paragraph(style=style)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        add_runs(p, it)


def numbered(items):
    """Đánh số thủ công để mỗi danh sách bắt đầu lại từ 1."""
    for i, it in enumerate(items, 1):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Cm(1)
        p.paragraph_format.first_line_indent = Cm(-0.6)
        add_runs(p, f"{i}. {it}")


def TODO(text):
    p = doc.add_paragraph()
    r = p.add_run("[SINH VIÊN TỰ THỰC HIỆN] " + text)
    r.font.highlight_color = WD_COLOR_INDEX.YELLOW
    r.italic = True
    return p


def caption(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    r.italic = True
    r.font.size = Pt(12)
    return p


def figure(path, cap, width_cm=16):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(path, width=Cm(width_cm))
    caption(cap)


def table(cap, header, rows, widths=None, size=11):
    c = caption(cap)
    c.paragraph_format.keep_with_next = True
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(header):
        cell = t.rows[0].cells[i]
        cell.text = ""
        r = cell.paragraphs[0].add_run(h)
        r.bold = True
        r.font.size = Pt(size)
        shade(cell, "D9E2F3")
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            p.paragraph_format.line_spacing = 1.1
            p.paragraph_format.space_after = Pt(0)
            add_runs(p, str(v))
            for r in p.runs:
                r.font.size = Pt(size)
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Cm(w)
    doc.add_paragraph()
    return t


def code(text):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.left_indent = Cm(0.5)
    r = p.add_run(text)
    set_font(r, name="Consolas", size=10)
    return p


def page_break():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


# ================================================================ TRANG BÌA
def cover_line(text, size=13, bold=False, space=6, todo=False):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(space)
    r = p.add_run(text)
    r.bold = bold
    r.font.size = Pt(size)
    if todo:
        r.font.highlight_color = WD_COLOR_INDEX.YELLOW
    return p


cover_line("[TÊN TRƯỜNG]", 14, True, todo=True)
cover_line("[TÊN KHOA]", 14, True, 60, todo=True)
cover_line("BÁO CÁO CUỐI KỲ", 22, True, 6)
cover_line("HỌC PHẦN: COMPUTER VISION", 15, True, 60)
cover_line("ĐỀ TÀI:", 14, True, 6)
cover_line("AI IMAGE CAPTION GENERATOR", 22, True, 6)
cover_line("HỆ THỐNG TỰ ĐỘNG MÔ TẢ NỘI DUNG HÌNH ẢNH BẰNG TIẾNG VIỆT", 15, True, 80)
for label, val in (("Giảng viên phụ trách:", "[Học hàm, học vị, họ tên giảng viên]"),
                   ("Sinh viên thực hiện:", "[Họ tên] – [MSSV]"),
                   ("Lớp:", "[Lớp]")):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(3.5)
    p.add_run(label + " ").bold = True
    r = p.add_run(val)
    r.font.highlight_color = WD_COLOR_INDEX.YELLOW
p = cover_line("", space=120)
cover_line("[Thành phố], tháng [..] năm [....]", 13, False, todo=True)
page_break()

# ================================================================ LỜI CAM ĐOAN
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("LỜI CAM ĐOAN VÀ KHAI BÁO SỬ DỤNG AI"); r.bold = True; r.font.size = Pt(16)
P("Sinh viên cam đoan đề tài “AI Image Caption Generator” là sản phẩm do cá nhân thực hiện: tự cài đặt, "
  "chạy thử và chịu trách nhiệm về toàn bộ mã nguồn, kết quả và nội dung báo cáo. Các mô hình học sâu "
  "sử dụng (BLIP, envit5) là mô hình huấn luyện sẵn của các nhóm tác giả được trích dẫn đầy đủ trong "
  "mục Tài liệu tham khảo.")
P("Theo quy định về trách nhiệm và đạo đức sử dụng AI của học phần, sinh viên khai báo: công cụ AI "
  "(Claude, Anthropic) đã được dùng để hỗ trợ viết mã nguồn và soạn thảo bản nháp các mục 1, 3, 4, 5, 6 "
  "của báo cáo; các nội dung này được trích dẫn là “Tài liệu tổng hợp từ AI” [30]. Sinh viên đã đọc lại, "
  "kiểm chứng và chỉnh sửa toàn bộ. Mục 2 (Cơ sở lý thuyết) do sinh viên tự viết từ sách và bài báo, "
  "không dùng nội dung do AI tạo ra.")
P("[[Sinh viên đọc kỹ, sửa lại đoạn khai báo trên cho đúng với thực tế, rồi ký tên.]]")
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
add_runs(p, "Sinh viên thực hiện\n\n\n[[Họ tên]]")
page_break()

# ================================================================ MỤC LỤC
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("MỤC LỤC"); r.bold = True; r.font.size = Pt(16)
add_field(doc.add_paragraph(), 'TOC \\o "1-3" \\h \\z \\u',
          "Nhấn chuột phải vào đây → Update Field để tạo mục lục.")
page_break()

# ================================================================ TỪ VIẾT TẮT
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("DANH MỤC TỪ VIẾT TẮT"); r.bold = True; r.font.size = Pt(16)
table("", ["Viết tắt", "Tiếng Anh", "Ý nghĩa"], [
    ["AI", "Artificial Intelligence", "Trí tuệ nhân tạo"],
    ["API", "Application Programming Interface", "Giao diện lập trình ứng dụng"],
    ["BLEU", "Bilingual Evaluation Understudy", "Thang đo độ trùng n-gram với câu tham chiếu"],
    ["BLIP", "Bootstrapping Language-Image Pre-training", "Mô hình tiền huấn luyện ảnh – ngôn ngữ"],
    ["CIDEr", "Consensus-based Image Description Evaluation", "Thang đo đánh giá câu mô tả ảnh"],
    ["CNN", "Convolutional Neural Network", "Mạng nơ-ron tích chập"],
    ["CPU / GPU", "Central / Graphics Processing Unit", "Bộ xử lý trung tâm / đồ họa"],
    ["DIP", "Digital Image Processing", "Xử lý ảnh số"],
    ["EXIF", "Exchangeable Image File Format", "Siêu dữ liệu ảnh (hướng xoay, máy chụp…)"],
    ["LSTM", "Long Short-Term Memory", "Mạng hồi quy bộ nhớ dài – ngắn"],
    ["ViT", "Vision Transformer", "Transformer cho ảnh"],
], widths=[2.5, 6.5, 7])
page_break()

# ================================================================ 1. INTRODUCTION
H("1. Introduction (Giới thiệu chung)")
H("1.1 Background", 2)
P("Lượng hình ảnh được tạo ra mỗi ngày từ điện thoại, camera và mạng xã hội rất lớn, nhưng phần lớn "
  "không đi kèm mô tả bằng lời. Điều này gây ra hai vấn đề thực tế. Thứ nhất, người khiếm thị hoặc "
  "thị lực kém không tiếp cận được nội dung ảnh; tiêu chuẩn tiếp cận nội dung web WCAG 2.1 yêu cầu mọi "
  "nội dung phi văn bản phải có văn bản thay thế (alt text) [29], nhưng việc viết tay cho từng ảnh tốn "
  "nhiều công sức. Thứ hai, kho ảnh lớn không có mô tả thì khó tìm kiếm và quản lý bằng từ khóa.")
P("Bài toán sinh mô tả ảnh tự động (image captioning) giải quyết cả hai vấn đề: cho máy tính nhận một "
  "bức ảnh và tự viết ra câu văn mô tả nội dung. Đây là bài toán giao thoa giữa thị giác máy tính (hiểu "
  "đối tượng, thuộc tính, hành động, bối cảnh trong ảnh) và xử lý ngôn ngữ tự nhiên (diễn đạt thành câu "
  "đúng ngữ pháp) [6], [7]. Các mô hình hiện đại phần lớn được huấn luyện và chỉ sinh câu bằng tiếng Anh "
  "[16], [19], trong khi dữ liệu mô tả ảnh tiếng Việt còn ít [18]. Vì vậy, một hệ thống sinh mô tả ảnh "
  "bằng tiếng Việt, chạy được trên máy tính cá nhân, có giá trị ứng dụng thực tế.")

H("1.2 Problem Statement (Xác định bài toán)", 2)
P("Đề tài xây dựng hệ thống **AI Image Caption Generator**: người dùng tải lên một ảnh JPG hoặc PNG, "
  "hệ thống trả về một hoặc nhiều câu mô tả nội dung ảnh bằng tiếng Việt (hoặc tiếng Anh). Ví dụ, với ảnh "
  "một chú gấu nâu đứng cạnh gốc cây giữa cánh đồng, hệ thống sinh ra: “Một con gấu nâu ngồi trên một cái "
  "cây chết. Phía sau là một ngọn núi.” Bảng 1.1 trả lời năm câu hỏi định hướng của đề tài.")
table("Bảng 1.1. Năm câu hỏi định hướng của đề tài", ["Câu hỏi", "Trả lời"], [
    ["Problem là gì?", "Ảnh không có mô tả bằng lời, nên người khiếm thị không tiếp cận được và kho ảnh khó tìm kiếm. Cần tự động sinh câu mô tả tiếng Việt cho ảnh."],
    ["Tại sao cần Computer Vision?", "Phải hiểu nội dung thị giác (đối tượng, màu sắc, hành động, bối cảnh) trực tiếp từ điểm ảnh; không có siêu dữ liệu văn bản nào thay thế được."],
    ["Người sử dụng là ai?", "Người khiếm thị và người hỗ trợ họ; người quản trị website, mạng xã hội cần alt text; người quản lý kho ảnh cá nhân hoặc tổ chức."],
    ["Tác động thực tiễn?", "Giảm công viết alt text thủ công, tăng khả năng tiếp cận nội dung, cho phép tìm ảnh bằng từ khóa tiếng Việt; chạy offline nên không gửi ảnh riêng tư ra ngoài."],
    ["Đầu vào – đầu ra – yêu cầu kỹ thuật?", "Vào: ảnh JPG/PNG ≤ 10 MB. Ra: câu mô tả tiếng Việt/Anh, các câu thay thế, thời gian từng bước (JSON). Chạy trên CPU, RAM 8 GB, không cần Internet sau khi tải mô hình."],
], widths=[4.5, 11.5])
P("Yêu cầu hệ thống được tóm tắt trong Bảng 1.2.")
table("Bảng 1.2. Yêu cầu chức năng (FR) và phi chức năng (NFR)", ["Mã", "Yêu cầu"], [
    ["FR1", "Nhận ảnh JPG/PNG qua giao diện web (kéo thả hoặc chọn file) và qua API."],
    ["FR2", "Kiểm tra và từ chối file sai định dạng hoặc lớn hơn 10 MB, kèm thông báo rõ ràng."],
    ["FR3", "Tiền xử lý ảnh: sửa hướng xoay, chuyển RGB, thay đổi kích thước, chuẩn hóa."],
    ["FR4", "Sinh câu mô tả chính, câu mô tả hậu cảnh và 0–5 câu thay thế."],
    ["FR5", "Dịch kết quả sang tiếng Việt; cho phép chọn giữ tiếng Anh."],
    ["FR6", "Hiển thị kết quả và thời gian xử lý của từng bước trong pipeline."],
    ["NFR1", "Chạy hoàn toàn offline trên CPU, máy RAM 8 GB."],
    ["NFR2", "Thời gian xử lý một ảnh dưới 30 giây trên CPU laptop phổ thông."],
    ["NFR3", "Mã nguồn chia module, dễ thay mô hình captioning hoặc mô hình dịch."],
    ["NFR4", "Đóng gói thành một thư mục chạy được bằng một lệnh, kèm hướng dẫn."],
], widths=[2, 14])
P("**Mục tiêu:** (1) xây dựng pipeline xử lý ảnh và hai mô hình AI hoàn chỉnh; (2) đạt các yêu cầu FR1–FR6 "
  "và NFR1–NFR4; (3) đánh giá định tính và định lượng chất lượng mô tả trên tập ảnh tự thu thập.")

H("1.3 Related Works / Literature Review", 2)
P("Các hướng tiếp cận bài toán sinh mô tả ảnh có thể chia thành bốn nhóm. **Nhóm thị giác máy tính truyền "
  "thống** dùng bộ phát hiện đối tượng dựa trên đặc trưng thủ công rồi điền vào mẫu câu hoặc truy hồi câu "
  "có sẵn [4], [5]. Các phép xử lý ảnh kiểu OpenCV (lọc, phát hiện cạnh, phân đoạn) chỉ trích xuất được "
  "đặc trưng mức thấp, không tự sinh ra ngôn ngữ, nên câu thu được cứng nhắc và thiếu đa dạng. **Nhóm mã "
  "hóa – giải mã CNN–RNN** dùng CNN trích đặc trưng ảnh và LSTM sinh câu [6], [7], sau đó được bổ sung cơ "
  "chế chú ý (attention) lên vùng ảnh [8] và lên các vùng đối tượng phát hiện bởi Faster R-CNN [9].")
P("**Nhóm Transformer** thay RNN bằng kiến trúc chú ý hoàn toàn [10], [11]. **Nhóm tiền huấn luyện ảnh – "
  "ngôn ngữ** huấn luyện trên hàng trăm triệu cặp ảnh – văn bản rồi chuyển giao sang bài toán sinh mô tả "
  "[12], [14]–[17]; trong đó BLIP [16] đạt kết quả cao trên COCO [19] và có mô hình công khai, chạy được "
  "trên CPU. Với tiếng Việt, UIT-ViIC [18] là bộ dữ liệu mô tả ảnh tiếng Việt đầu tiên, nhưng quy mô còn "
  "nhỏ so với COCO. Bảng 1.3 tóm lược 13 công trình liên quan.")
table("Bảng 1.3. Tóm lược các công trình liên quan", ["#", "Công trình", "Phương pháp", "Ưu điểm", "Nhược điểm"], [
    ["1", "Farhadi và cs., 2010 [4]", "Ánh xạ ảnh và câu vào không gian ý nghĩa, truy hồi câu", "Đơn giản, câu đúng ngữ pháp", "Chỉ dùng câu có sẵn, không tạo câu mới"],
    ["2", "BabyTalk, 2013 [5]", "Phát hiện đối tượng, thuộc tính + mẫu câu", "Dễ giải thích", "Câu cứng nhắc, phụ thuộc bộ phát hiện"],
    ["3", "Show and Tell, 2015 [6]", "CNN (GoogLeNet) + LSTM", "Sinh câu mới, huấn luyện đầu–cuối", "Chỉ một vector cho cả ảnh, dễ bỏ sót chi tiết"],
    ["4", "Karpathy & Fei-Fei, 2015 [7]", "Căn chỉnh vùng ảnh – từ, RNN sinh câu", "Mô tả được từng vùng", "Huấn luyện phức tạp"],
    ["5", "Show, Attend and Tell, 2015 [8]", "CNN + LSTM + attention mềm/cứng", "Nhìn đúng vùng khi sinh từng từ", "RNN tuần tự, chậm"],
    ["6", "Bottom-Up Top-Down, 2018 [9]", "Đặc trưng vùng Faster R-CNN + attention", "Chính xác hơn rõ rệt trên COCO", "Cần bộ phát hiện nặng"],
    ["7", "M² Transformer, 2020 [11]", "Encoder–decoder Transformer có bộ nhớ", "Mô hình hóa quan hệ giữa vùng tốt", "Cần GPU, dữ liệu lớn"],
    ["8", "Oscar, 2020 [12]", "Tiền huấn luyện dùng nhãn đối tượng làm điểm neo", "Căn chỉnh ảnh–văn bản tốt", "Vẫn cần bộ phát hiện đối tượng"],
    ["9", "CLIP, 2021 [14]", "Học tương phản 400 triệu cặp ảnh–văn bản", "Biểu diễn mạnh, zero-shot", "Không tự sinh câu"],
    ["10", "GIT, 2022 [15]", "Một encoder ảnh + một decoder văn bản", "Kiến trúc gọn, kết quả cao", "Mô hình lớn"],
    ["11", "BLIP, 2022 [16]", "ViT + MED, lọc dữ liệu CapFilt", "Mạnh, công khai, chạy được trên CPU", "Chỉ tiếng Anh, câu ngắn"],
    ["12", "BLIP-2, 2023 [17]", "Encoder ảnh đóng băng + Q-Former + LLM", "Mô tả phong phú hơn", "Rất nặng, cần GPU"],
    ["13", "UIT-ViIC, 2020 [18]", "Bộ dữ liệu và mô hình mô tả ảnh tiếng Việt", "Sinh trực tiếp tiếng Việt", "Dữ liệu nhỏ, chủ đề hẹp"],
], widths=[0.8, 3.4, 4.4, 3.7, 3.7], size=10)
P("Từ khảo sát trên, đề tài chọn BLIP [16] làm mô hình captioning vì cân bằng tốt giữa chất lượng, khả năng "
  "chạy trên CPU và tính sẵn có; khắc phục hạn chế chỉ hỗ trợ tiếng Anh bằng một mô hình dịch Anh – Việt "
  "chạy offline [22], [23].")

H("1.4 Scope & Contributions", 2)
P("**Phạm vi:** hệ thống dùng mô hình huấn luyện sẵn theo hướng transfer learning, không huấn luyện lại; "
  "tiếng Việt có được qua bước dịch máy; chạy trên CPU của máy cá nhân; đầu vào là ảnh tĩnh JPG/PNG, chưa "
  "xử lý video hay camera trực tiếp.")
P("**Đóng góp kỹ thuật của sinh viên:**")
bullets([
    "Thiết kế pipeline 5 bước gồm chuỗi biến đổi DIP, hai mô hình AI và bước hậu xử lý, mỗi bước là một module độc lập.",
    "Cài đặt bước tiền xử lý: kiểm tra định dạng thật của file, xoay theo EXIF, ghép kênh alpha, thu nhỏ giữ tỉ lệ, chuẩn hóa theo thống kê của BLIP.",
    "Thiết kế chiến lược sinh ba loại câu: beam search cho câu chính, prompt có điều kiện “in the background,” cho câu hậu cảnh, nucleus sampling cho câu thay thế.",
    "Cài đặt hậu xử lý câu: lọc từ nhiễu đặc trưng của BLIP, bỏ từ lặp, loại câu hậu cảnh trùng, ghép câu hậu cảnh cho bản dịch tự nhiên.",
    "Tối ưu để chạy trên máy RAM 8 GB: chọn BLIP-base, nạp mô hình dạng bfloat16, nạp một lần và dùng lại.",
    "Xây dựng web app Flask có API JSON, giao diện hiển thị từng bước, công cụ dòng lệnh; đóng gói toàn bộ vào một thư mục.",
])

# ================================================================ 2. THEORY (SV tự viết)
page_break()
H("2. Theoretical Background (Cơ sở lý thuyết)")
TODO("Theo hướng dẫn của học phần, mục này KHÔNG chấp nhận nội dung do AI tạo ra. Sinh viên tự viết bằng lời "
     "của mình, chỉ dùng sách và bài báo. Dưới đây chỉ là dàn ý: các khái niệm cần trình bày và nguồn nên đọc. "
     "Xóa các dòng tô vàng sau khi viết xong.")
outline = [
    ("2.1 Biểu diễn ảnh số và không gian màu",
     "Ảnh số dạng ma trận điểm ảnh; không gian màu RGB, ảnh có kênh alpha (RGBA), ảnh bảng màu; phép ghép alpha lên nền.",
     "Gonzalez & Woods [1] chương 2 và 6; Szeliski [2] chương 2–3."),
    ("2.2 Biến đổi hình học và nội suy",
     "Phép xoay, lật ảnh (dùng khi sửa hướng EXIF); thay đổi kích thước và các phương pháp nội suy (lân cận gần nhất, song tuyến, bicubic, Lanczos); hiện tượng răng cưa khi thu nhỏ mạnh.",
     "Gonzalez & Woods [1] chương 2; Szeliski [2] chương 3."),
    ("2.3 Chuẩn hóa dữ liệu đầu vào",
     "Chuẩn hóa z-score theo từng kênh màu: x' = (x/255 − μ)/σ; lý do phải dùng đúng μ, σ của dữ liệu huấn luyện.",
     "Goodfellow và cs. [3] chương 8; Gonzalez & Woods [1]."),
    ("2.4 Cơ chế attention và Transformer",
     "Self-attention, cross-attention, công thức Attention(Q, K, V) = softmax(QKᵀ/√d)V; encoder–decoder Transformer.",
     "Vaswani và cs. [10]; Goodfellow và cs. [3] chương 10."),
    ("2.5 Vision Transformer (ViT)",
     "Chia ảnh thành các mảnh (patch) 16×16, nhúng tuyến tính, mã hóa vị trí; so sánh với CNN.",
     "Dosovitskiy và cs. [13]; Szeliski [2] chương 5."),
    ("2.6 Mô hình BLIP và transfer learning",
     "Kiến trúc MED (encoder ảnh, encoder văn bản, decoder có điều kiện ảnh); ba hàm mục tiêu ITC, ITM, LM; kỹ thuật CapFilt; khái niệm transfer learning và zero-shot.",
     "Li và cs. [16]; Goodfellow và cs. [3] mục 15.2."),
    ("2.7 Giải mã chuỗi: beam search và nucleus sampling",
     "Greedy decoding, beam search, nucleus (top-p) sampling, nhiệt độ (temperature), repetition penalty.",
     "Holtzman và cs. [21]; Vinyals và cs. [6]."),
    ("2.8 Dịch máy với T5",
     "Mô hình text-to-text T5; mô hình envit5 cho cặp Anh – Việt.",
     "Raffel và cs. [22]; Ngo và cs. [23]."),
    ("2.9 Thang đo đánh giá câu mô tả",
     "BLEU (độ chính xác n-gram, brevity penalty), METEOR, CIDEr (TF-IDF n-gram, đồng thuận nhiều câu tham chiếu).",
     "Papineni và cs. [24]; Banerjee & Lavie [25]; Vedantam và cs. [26]."),
    ("2.10 Công cụ sử dụng",
     "PyTorch, thư viện Hugging Face Transformers, Pillow, Flask.",
     "Paszke và cs. [27]; Wolf và cs. [28]."),
]
for title, what, src in outline:
    H(title, 2)
    TODO(f"Nội dung cần trình bày: {what} Nguồn: {src}")

# ================================================================ 3. SYSTEM DESIGN
page_break()
H("3. System Design (Thiết kế hệ thống)")
H("3.1 System Architecture", 2)
P("Hệ thống là một pipeline nối tiếp gồm chuỗi biến đổi xử lý ảnh số, hai mô hình AI và bước hậu xử lý, "
  "theo khuôn mẫu Ảnh đầu vào → Tiền xử lý / DIP → Mô hình CV → Hậu xử lý → Ứng dụng (Hình 3.1). Đầu ra "
  "của bước trước là đầu vào của bước sau, và mỗi bước nằm trong một module Python riêng.")
figure(os.path.join(FIG, "fig_architecture.png"), "Hình 3.1. Sơ đồ kiến trúc tổng quan của hệ thống")
P("Bảng 3.1 giải thích vai trò, thứ tự và lý do lựa chọn từng bước.")
table("Bảng 3.1. Vai trò, thứ tự và lý do của từng bước xử lý", ["#", "Bước", "Loại", "Vai trò", "Lý do chọn và đặt ở vị trí này"], [
    ["1", "Kiểm tra định dạng, kích thước", "DIP / kiểm tra", "Chỉ nhận JPEG, PNG ≤ 10 MB; đọc định dạng thật bằng Pillow", "Loại ảnh lỗi sớm nhất, trước khi tốn tài nguyên; không tin đuôi file"],
    ["2", "Xoay theo EXIF", "DIP: biến đổi hình học", "Đưa ảnh chụp điện thoại về đúng chiều", "Phải làm trước resize: mô hình cần thấy ảnh đúng chiều"],
    ["3", "Chuyển về RGB", "DIP: không gian màu", "RGBA, ảnh xám, ảnh bảng màu → RGB 3 kênh; alpha ghép lên nền trắng", "Mô hình chỉ nhận 3 kênh; nền trắng tránh vùng trong suốt thành đen"],
    ["4", "Thu nhỏ giữ tỉ lệ", "DIP: nội suy Lanczos", "Cạnh dài nhất ≤ 512 px", "Giảm bộ nhớ, thời gian; Lanczos hạn chế răng cưa khi thu nhỏ mạnh (4K → 512)"],
    ["5", "Resize 384×384, chuẩn hóa", "DIP: nội suy bicubic, chuẩn hóa z-score", "Tạo tensor 3×384×384 theo mean/std của BLIP", "Khớp phân phối dữ liệu lúc huấn luyện BLIP"],
    ["6", "Sinh câu tiếng Anh", "Mô hình AI 1: BLIP", "Câu chính, câu hậu cảnh, câu thay thế", "Mô hình tiền huấn luyện mạnh, chạy được trên CPU (mục 1.3)"],
    ["7", "Hậu xử lý câu", "Xử lý văn bản", "Lọc từ nhiễu, bỏ lặp, ghép câu hậu cảnh", "Sửa lỗi đã biết của BLIP trước khi dịch để bản dịch sạch"],
    ["8", "Dịch Anh → Việt", "Mô hình AI 2: envit5", "Dịch tất cả câu theo một lô", "BLIP chỉ sinh tiếng Anh; dịch offline, không gửi dữ liệu ra ngoài"],
], widths=[0.7, 3, 2.8, 4.6, 4.9], size=10)

H("3.2 Data Flow Diagram", 2)
P("Hình 3.2 mô tả luồng dữ liệu của một yêu cầu, từ lúc người dùng gửi ảnh đến khi nhận kết quả JSON. "
  "Bảng 3.2 nêu kiểu dữ liệu trên từng cạnh.")
figure(os.path.join(FIG, "fig_dataflow.png"), "Hình 3.2. Sơ đồ luồng dữ liệu đầu vào – đầu ra", width_cm=14)
table("Bảng 3.2. Dữ liệu truyền giữa các module", ["Từ → Đến", "Dữ liệu", "Kiểu / kích thước"], [
    ["Trình duyệt → app.py", "Ảnh + ngôn ngữ + số câu thay thế", "HTTP POST multipart/form-data"],
    ["app.py → preprocessing", "Nội dung file ảnh", "bytes, ≤ 10 MB"],
    ["preprocessing → captioner", "Ảnh đã xử lý + thông tin ảnh", "PIL.Image RGB, cạnh dài ≤ 512 px; dict info"],
    ["Bên trong captioner", "Tensor đầu vào mô hình", "Tensor 1×3×384×384, bfloat16"],
    ["captioner → translator", "Câu tiếng Anh", "dict: main, background, sentences, alternatives"],
    ["translator → pipeline", "Câu tiếng Việt", "list[str]"],
    ["app.py → Trình duyệt", "Kết quả tổng hợp", "JSON: description, result, steps, image_info, total_ms"],
], widths=[4.2, 5, 6.8])

H("3.3 Module Design", 2)
table("Bảng 3.3. Thiết kế các module", ["Module", "Chức năng", "Input", "Output", "Vai trò trong hệ thống"], [
    ["config.py", "Cấu hình mô hình, kích thước ảnh, tham số sinh câu, thư mục cache", "Biến môi trường", "Hằng số cấu hình", "Một nơi duy nhất để đổi mô hình, tham số"],
    ["pipeline/preprocessing.py (ImagePreprocessor)", "Kiểm tra, xoay EXIF, RGB, resize, chuẩn hóa", "bytes ảnh", "PIL.Image RGB + dict info", "Bước 2: chuỗi biến đổi DIP"],
    ["pipeline/captioner.py (BlipCaptioner)", "Nạp BLIP, sinh 3 loại câu, hậu xử lý câu", "PIL.Image", "dict câu tiếng Anh", "Bước 3: mô hình AI 1"],
    ["pipeline/translator.py (Translator)", "Nạp envit5, dịch theo lô", "list[str] tiếng Anh", "list[str] tiếng Việt", "Bước 4: mô hình AI 2"],
    ["pipeline/pipeline.py (CaptionPipeline)", "Gọi lần lượt các bước, đo thời gian", "bytes, ngôn ngữ, số câu thay thế", "dict kết quả", "Điều phối toàn pipeline"],
    ["app.py", "Web server Flask, API, nạp mô hình nền", "HTTP request", "HTML, JSON", "Bước 1 và 5: giao tiếp người dùng"],
    ["templates/, static/", "Giao diện kéo thả ảnh, hiển thị 5 bước", "Thao tác người dùng", "Yêu cầu HTTP, kết quả hiển thị", "Lớp trình bày"],
    ["cli.py", "Chạy pipeline từ dòng lệnh, nhiều ảnh", "Đường dẫn ảnh", "Văn bản hoặc JSON", "Kiểm thử, xử lý lô"],
], widths=[3.6, 3.8, 2.6, 2.8, 3.2], size=10)

H("3.4 Hardware/Software Setup", 2)
P("Hệ thống không dùng camera chuyên dụng: ảnh đầu vào là ảnh chụp từ điện thoại, máy ảnh hoặc ảnh có sẵn, "
  "người dùng tải lên qua trình duyệt. Cấu hình máy chạy thử nghiệm và phần mềm được nêu trong Bảng 3.4 và 3.5.")
table("Bảng 3.4. Cấu hình phần cứng thử nghiệm", ["Thành phần", "Thông số"], [
    ["CPU", "Intel Core i5-1135G7 @ 2.40 GHz (11th Gen)"],
    ["RAM", "7,7 GB"],
    ["GPU", "Không dùng (chạy hoàn toàn trên CPU)"],
    ["Hệ điều hành", "Windows 11 Home"],
    ["Nguồn ảnh", "Ảnh JPG/PNG tự chụp và ảnh mẫu; [[bổ sung nguồn ảnh của tập đánh giá]]"],
], widths=[4, 12])
table("Bảng 3.5. Phần mềm và mô hình sử dụng", ["Thành phần", "Phiên bản", "Vai trò"], [
    ["Python", "3.12.13", "Ngôn ngữ lập trình"],
    ["PyTorch (CPU)", "2.15.0", "Chạy mô hình học sâu [27]"],
    ["Hugging Face Transformers", "4.57.6", "Nạp BLIP, envit5 [28]"],
    ["Pillow", "13.0.0", "Đọc ảnh, biến đổi hình học, nội suy"],
    ["NumPy", "2.5.5", "Tính toán tensor chuẩn hóa"],
    ["Flask", "3.1.3", "Web server, API"],
    ["SentencePiece", "0.2.3", "Tách từ cho mô hình T5"],
    ["Salesforce/blip-image-captioning-base", "—", "Mô hình sinh mô tả ảnh [16]"],
    ["VietAI/envit5-translation", "—", "Mô hình dịch Anh – Việt [22], [23]"],
], widths=[6, 2.8, 7.2])

# ================================================================ 4. IMPLEMENTATION
page_break()
H("4. System Implementation (Xây dựng hệ thống)")
H("4.1 Data Collection", 2)
P("Hệ thống không huấn luyện lại mô hình: BLIP-base đã được huấn luyện sẵn trên dữ liệu ảnh – văn bản quy "
  "mô lớn và tinh chỉnh cho bài toán sinh mô tả trên COCO [16], [19]. Theo yêu cầu của học phần, dữ liệu "
  "dùng để **đánh giá** phải do sinh viên tự thu thập. Quy trình thu thập như sau:")
numbered([
    "Chụp hoặc thu thập [[N]] ảnh, chia đều theo các nhóm chủ đề: người, động vật, đồ vật, đường phố – phương tiện, phong cảnh, trong nhà.",
    "Đa dạng điều kiện ánh sáng: ban ngày ngoài trời, trong nhà, thiếu sáng / ban đêm, ngược sáng ([[số ảnh mỗi điều kiện]]).",
    "Gán nhãn: mỗi ảnh có [[3]] câu mô tả tham chiếu tiếng Việt, do [[sinh viên và 2 người khác]] viết độc lập, lưu trong file CSV (cột: tên ảnh, câu 1, câu 2, câu 3). Công cụ: [[bảng tính / Label Studio]].",
    "Chia dữ liệu: vì không huấn luyện, toàn bộ [[N]] ảnh dùng làm tập kiểm thử. Nếu tinh chỉnh mô hình ở giai đoạn sau, chia train/val/test theo tỉ lệ 70/15/15.",
])
TODO("Thu thập tập ảnh đánh giá theo quy trình trên, điền số liệu vào các chỗ tô vàng và bổ sung Bảng 4.1 thống kê số ảnh theo chủ đề × điều kiện ánh sáng.")

H("4.2 Model / Algorithm Development", 2)
P("**Tiền xử lý (preprocessing.py).** Ảnh được đọc bằng Pillow, kiểm tra định dạng thật (thuộc tính "
  "format) thay vì đuôi file. Hàm ImageOps.exif_transpose áp dụng phép xoay/lật ghi trong EXIF. Ảnh có kênh "
  "alpha được ghép lên nền trắng, các chế độ màu khác chuyển về RGB. Ảnh được thu nhỏ bằng nội suy Lanczos "
  "để cạnh dài nhất không quá 512 px. Cuối cùng, BlipProcessor đưa ảnh về 384×384 bằng nội suy bicubic, "
  "chia cho 255 và chuẩn hóa theo mean = (0,481; 0,458; 0,408), std = (0,269; 0,261; 0,276).")
code("img = ImageOps.exif_transpose(img)            # xoay theo EXIF\n"
     "img = self._to_rgb(img)                       # RGBA -> RGB trên nền trắng\n"
     "img.thumbnail((512, 512), Image.Resampling.LANCZOS)\n"
     "arr = (np.asarray(resized) / 255.0 - BLIP_MEAN) / BLIP_STD   # 3x384x384")
P("**Sinh câu (captioner.py).** Mô hình được gọi ba lần cho mỗi ảnh với các tham số trong Bảng 4.2.")
table("Bảng 4.2. Cấu hình sinh câu của BLIP", ["Loại câu", "Phương pháp", "Tham số"], [
    ["Câu chính", "Beam search", "num_beams = 5, repetition_penalty = 1,3, max_new_tokens = 40"],
    ["Câu hậu cảnh", "Sinh có điều kiện với prompt “in the background,”", "num_beams = 5, repetition_penalty = 1,3"],
    ["Câu thay thế", "Nucleus sampling", "top_p = 0,9, temperature = 0,8, sinh 2k câu, giữ k câu không trùng (k = 0–5)"],
], widths=[3, 5.5, 7.5])
P("**Hậu xử lý câu.** Biểu thức chính quy loại bỏ các từ vô nghĩa BLIP hay sinh ra (“arafed”, “araffe”) và từ "
  "lặp liên tiếp; câu hậu cảnh bị bỏ nếu hơn 80% số từ trùng với câu chính. Khi câu hậu cảnh chỉ là cụm danh "
  "từ (ví dụ “a mountain”), hệ thống ghép thành “In the background is a mountain” để bản dịch tiếng Việt tự "
  "nhiên (“Phía sau là một ngọn núi.”) thay vì câu cụt.")
P("**Dịch (translator.py).** Các câu được thêm tiền tố “en: ” theo định dạng của envit5, dịch theo một lô "
  "với beam search 4 nhánh, max_length = 256; tiền tố “vi: ” ở đầu ra được loại bỏ.")
P("**Tối ưu bộ nhớ.** Mô hình được nạp với kiểu bfloat16 và low_cpu_mem_usage, giảm khoảng một nửa bộ nhớ "
  "so với float32; mô hình nạp một lần khi khởi động server và được bảo vệ bằng khóa luồng khi nhiều yêu cầu "
  "đến cùng lúc. **Cấu hình huấn luyện:** không áp dụng, do hệ thống dùng mô hình huấn luyện sẵn (zero-shot "
  "transfer).")

H("4.3 Application Development", 2)
P("Ứng dụng là một web app Flask. Mô hình được nạp trong một luồng nền khi server khởi động; giao diện "
  "hiển thị trạng thái “Đang tải mô hình” cho đến khi sẵn sàng. Bảng 4.3 liệt kê các API.")
table("Bảng 4.3. Các API của ứng dụng", ["Phương thức, đường dẫn", "Tham số", "Kết quả"], [
    ["GET /", "—", "Trang giao diện"],
    ["GET /api/status", "—", "Trạng thái nạp mô hình, tên mô hình"],
    ["POST /api/caption", "image (file), language (vi | en), alternatives (0–5)", "JSON: description, result.english, result.vietnamese, steps (5 bước + ms), image_info, total_ms"],
], widths=[4, 5.5, 6.5])
P("Giao diện cho phép kéo thả ảnh, chọn ngôn ngữ và số câu thay thế. Năm bước của pipeline được vẽ theo đúng "
  "sơ đồ Hình 3.1; mỗi bước sáng lên khi hoàn tất và hiển thị thời gian xử lý. Kết quả có nút sao chép và hiển "
  "thị câu gốc tiếng Anh. Ngoài ra, cli.py cho phép xử lý nhiều ảnh từ dòng lệnh và xuất JSON.")
TODO("Chèn Hình 4.1: ảnh chụp màn hình giao diện web sau khi chạy với ảnh gấu (chạy run.bat, mở http://127.0.0.1:5000).")

H("4.4 Deployment / Packaging", 2)
P("Sản phẩm được đóng gói thành một thư mục tự chứa: trình thông dịch Python (.python/), môi trường ảo "
  "(venv/), mô hình đã tải (models/, khoảng 3 GB) và mã nguồn. Máy chạy không cần Internet và không cần cài "
  "Python riêng. Cấu trúc thư mục:")
code("thigiacmaytinh/\n"
     "├── run.bat              khởi động web app (nhấp đúp)\n"
     "├── app.py, cli.py, config.py, requirements.txt, README.md\n"
     "├── pipeline/            preprocessing, captioner, translator, pipeline\n"
     "├── templates/, static/  giao diện web\n"
     "├── samples/             ảnh mẫu\n"
     "├── models/              mô hình BLIP-base, envit5 (tải sẵn)\n"
     "└── .python/, venv/      Python 3.12 và thư viện")
P("**Hướng dẫn cài đặt trên máy mới** (khi không sao chép nguyên thư mục):")
numbered([
    "Cài uv, sau đó: uv python install 3.12 và uv venv venv --python 3.12.",
    "Cài thư viện: uv pip install torch --index-url https://download.pytorch.org/whl/cpu, rồi uv pip install -r requirements.txt.",
    "Lần chạy đầu tiên tự tải mô hình (khoảng 3 GB) vào thư mục models/.",
])
P("**Khởi động và demo:** nhấp đúp run.bat, đợi dòng “Mô hình đã sẵn sàng” (1–2 phút), mở "
  "http://127.0.0.1:5000, kéo thả một ảnh và bấm “Tạo mô tả”. Dữ liệu đầu vào: ảnh JPG/PNG ≤ 10 MB; kết quả: "
  "câu mô tả tiếng Việt, câu gốc tiếng Anh, các câu thay thế và thời gian từng bước. Lưu ý: môi trường ảo ghi "
  "đường dẫn tuyệt đối, nên thư mục phải đặt đúng đường dẫn D:\\thigiacmaytinh, hoặc tạo lại môi trường theo "
  "các bước trên.")

# ================================================================ 5. RESULTS
page_break()
H("5. Results and Evaluation (Kết quả và đánh giá)")
H("5.1 Qualitative Evaluation", 2)
P("Hình 5.1 là kết quả với một ảnh thực tế độ phân giải 3840×2160: gấu nâu non đứng bám vào gốc cây khô giữa "
  "cánh đồng cỏ, phía sau là rừng thông và núi.")
figure(os.path.join(FIG, "fig_bear_result.jpg"), "Hình 5.1. Kết quả mô tả ảnh gấu nâu", width_cm=14)
table("Bảng 5.1. Đầu ra chi tiết của hệ thống với ảnh gấu", ["Loại câu", "Tiếng Anh (BLIP)", "Tiếng Việt (envit5)"], [
    ["Câu chính", "A brown bear sitting on top of a dead tree.", "Một con gấu nâu ngồi trên một cái cây chết."],
    ["Câu hậu cảnh", "In the background is a mountain.", "Phía sau là một ngọn núi."],
    ["Câu thay thế (một lần chạy)", "—", "Bầu trời đầy mây. / Một con gấu đứng trên gốc cây chết. / Con gấu đang ngồi trên cây."],
], widths=[3.4, 6.3, 6.3])
P("Hệ thống nhận đúng đối tượng chính (con gấu), thuộc tính (màu nâu), vật thể liên quan (thân cây chết) và "
  "hậu cảnh (ngọn núi); một câu thay thế còn mô tả được bầu trời nhiều mây. Các điểm chưa chính xác: tư thế "
  "“ngồi trên” chưa đúng (gấu đứng bám vào gốc cây), và “cái cây chết” là cách dịch sát nghĩa, kém tự nhiên "
  "hơn “gốc cây khô”. Bảng 5.2 so sánh trước và sau hai cải tiến của sinh viên.")
table("Bảng 5.2. So sánh trước và sau cải tiến", ["Cải tiến", "Trước", "Sau"], [
    ["Thêm câu hậu cảnh (prompt có điều kiện)", "Một con gấu nâu ngồi trên một cái cây chết.", "Một con gấu nâu ngồi trên một cái cây chết. Phía sau là một ngọn núi."],
    ["Ghép câu hậu cảnh có động từ trước khi dịch", "Ở phía sau, một ngọn núi.", "Phía sau là một ngọn núi."],
], widths=[4.6, 5.7, 5.7])
TODO("Bổ sung tối thiểu 6–10 ảnh từ tập tự thu thập (mỗi chủ đề, mỗi điều kiện ánh sáng một ảnh), cả trường hợp đúng và sai, kèm nhận xét.")

H("5.2 Quantitative Evaluation", 2)
P("**Hiệu năng.** Bảng 5.3 là thời gian xử lý đo được trên máy ở Bảng 3.4.")
table("Bảng 5.3. Thời gian xử lý ảnh gấu (CPU, BLIP-base, bfloat16)", ["Bước", "Qua web API (mô hình đã nạp)", "Qua cli.py (gồm nạp mô hình)"], [
    ["Tiền xử lý", "109 ms", "150 ms"],
    ["BLIP sinh câu", "11 362 ms", "21 705 ms"],
    ["Dịch Anh → Việt", "2 507 ms", "9 224 ms"],
    ["Tổng", "13 979 ms", "31 080 ms"],
], widths=[4.5, 5.75, 5.75])
P("Bước BLIP chiếm khoảng 81% thời gian khi mô hình đã nạp sẵn, vì phải chạy ba lần sinh câu. Thời gian "
  "14 giây/ảnh đạt yêu cầu NFR2 (dưới 30 giây). Một lần đo khác qua API cho tổng 19 122 ms, cho thấy thời "
  "gian dao động theo tải của máy. Phiên bản BLIP-large (1,9 GB, float32) không nạp được trên máy này do "
  "thiếu RAM, nên hệ thống dùng BLIP-base.")
P("**Chất lượng mô tả.** Với bài toán sinh văn bản, confusion matrix và accuracy không áp dụng được; các thang "
  "đo chuẩn là BLEU-4 [24], METEOR [25] và CIDEr [26], so câu sinh ra với các câu tham chiếu tiếng Việt của "
  "tập ở mục 4.1. Bảng 5.4 là kế hoạch so sánh với baseline.")
table("Bảng 5.4. Kết quả định lượng trên tập ảnh tự thu thập", ["Cấu hình", "BLEU-4", "METEOR", "CIDEr", "Đánh giá thủ công (% đúng)"], [
    ["Baseline: BLIP-base, chỉ câu chính, dịch opus-mt-en-vi", "[[ ]]", "[[ ]]", "[[ ]]", "[[ ]]"],
    ["BLIP-base, chỉ câu chính, dịch envit5", "[[ ]]", "[[ ]]", "[[ ]]", "[[ ]]"],
    ["Hệ thống đề xuất: câu chính + câu hậu cảnh, dịch envit5", "[[ ]]", "[[ ]]", "[[ ]]", "[[ ]]"],
], widths=[6.4, 2, 2, 2, 3.6], size=10)
TODO("Chạy đánh giá trên tập ảnh tự thu thập và điền Bảng 5.4. Đánh giá thủ công: mỗi câu chấm 0 (sai), 1 (đúng một phần), 2 (đúng); báo cáo tỉ lệ câu đạt 2 điểm. Có thể thêm biểu đồ điểm theo chủ đề và điều kiện ánh sáng.")

H("5.3 Discussion", 2)
P("**Điểm mạnh:** chạy hoàn toàn offline trên CPU laptop phổ thông, không gửi ảnh ra ngoài; nhận đúng đối "
  "tượng chính và bối cảnh trong ảnh thử nghiệm; mỗi bước là một module độc lập nên dễ thay mô hình; giao "
  "diện minh bạch, hiển thị thời gian từng bước.")
P("**Hạn chế:** câu mô tả ngắn (1–2 câu) do BLIP được huấn luyện trên caption ngắn kiểu COCO; tiếng Việt qua "
  "trung gian dịch máy nên lỗi của BLIP bị mang sang bản dịch và cách diễn đạt đôi khi chưa tự nhiên; BLIP "
  "đưa ảnh về 384×384 không giữ tỉ lệ, làm méo ảnh rất ngang hoặc rất dọc; tốc độ 14 giây/ảnh còn chậm cho "
  "ứng dụng thời gian thực.")
P("**Các lỗi hệ thống đã gặp và cách xử lý:**")
table("Bảng 5.5. Lỗi hệ thống và cách khắc phục", ["Lỗi", "Nguyên nhân", "Khắc phục"], [
    ["Chương trình dừng đột ngột (access violation) khi nạp BLIP-large", "Máy chỉ còn khoảng 1 GB RAM trống, ổ C đầy nên bộ nhớ ảo không mở rộng được", "Dùng BLIP-base, nạp dạng bfloat16"],
    ["Không tải được mô hình (No space left on device)", "Thư viện mặc định lưu mô hình vào ổ C đã đầy", "Đặt toàn bộ Python, thư viện, mô hình, file tạm vào thư mục dự án trên ổ D"],
    ["Câu chứa từ vô nghĩa “arafed”", "Lỗi đã biết của BLIP, học từ dữ liệu web nhiễu", "Lọc bằng biểu thức chính quy"],
    ["Bản dịch câu hậu cảnh bị cụt", "Câu tiếng Anh ghép thiếu động từ", "Ghép thành “In the background is …”"],
    ["Mô tả sai tư thế (“ngồi” thay vì “đứng bám”)", "Giới hạn của mô hình", "Chưa khắc phục; hướng: mô hình lớn hơn hoặc tinh chỉnh"],
], widths=[4.8, 5.6, 5.6], size=10)

# ================================================================ 6. CONCLUSION
H("6. Conclusion & Future Work (Kết luận và phát triển tương lai)")
P("Đề tài đã xây dựng hoàn chỉnh hệ thống sinh mô tả ảnh bằng tiếng Việt, gồm chuỗi tiền xử lý ảnh số, mô hình "
  "BLIP, bước hậu xử lý, mô hình dịch envit5 và web app đóng gói chạy được trên máy cá nhân. Hệ thống đáp ứng "
  "các yêu cầu chức năng FR1–FR6 và phi chức năng NFR1–NFR4.")
bullets([
    "**Tính khả thi:** chạy được trên laptop Core i5, RAM 8 GB, không cần GPU hay Internet; đủ cho ứng dụng không đòi hỏi thời gian thực như tạo alt text hay gắn nhãn kho ảnh.",
    "**Chi phí / hiệu năng:** không tốn phí API; khoảng 14 giây/ảnh trên CPU. Có GPU, có thể dùng BLIP-large hoặc BLIP-2 để có mô tả tốt hơn và nhanh hơn.",
    "**Tiềm năng ứng dụng:** công cụ tạo alt text cho website, mạng xã hội; ứng dụng hỗ trợ người khiếm thị; tìm kiếm ảnh bằng tiếng Việt trong kho ảnh cá nhân hoặc doanh nghiệp.",
])
P("**Kế hoạch mở rộng:**")
numbered([
    "Tinh chỉnh mô hình trên bộ dữ liệu tiếng Việt như UIT-ViIC [18] để sinh tiếng Việt trực tiếp, bỏ bước dịch.",
    "Thêm bước tăng cường ảnh (cân bằng histogram, khử nhiễu) cho ảnh thiếu sáng và đánh giá tác động lên chất lượng mô tả.",
    "Đọc mô tả bằng giọng nói (text-to-speech) và đóng gói thành ứng dụng di động cho người khiếm thị.",
    "Triển khai dạng dịch vụ đám mây (cloud API) có GPU; tích hợp với camera IoT để mô tả khung hình định kỳ.",
    "Thử mô hình thị giác – ngôn ngữ lớn hơn (BLIP-2 [17]) để sinh đoạn mô tả nhiều câu, chi tiết hơn.",
])

# ================================================================ 7. REFERENCES
page_break()
H("7. References (Tài liệu tham khảo)")
refs = [
    "R. C. Gonzalez and R. E. Woods, Digital Image Processing, 4th ed. New York, NY, USA: Pearson, 2018.",
    "R. Szeliski, Computer Vision: Algorithms and Applications, 2nd ed. Cham, Switzerland: Springer, 2022.",
    "I. Goodfellow, Y. Bengio, and A. Courville, Deep Learning. Cambridge, MA, USA: MIT Press, 2016.",
    "A. Farhadi et al., “Every picture tells a story: Generating sentences from images,” in Proc. Eur. Conf. Comput. Vis. (ECCV), 2010, pp. 15–29.",
    "G. Kulkarni et al., “BabyTalk: Understanding and generating simple image descriptions,” IEEE Trans. Pattern Anal. Mach. Intell., vol. 35, no. 12, pp. 2891–2903, 2013.",
    "O. Vinyals, A. Toshev, S. Bengio, and D. Erhan, “Show and tell: A neural image caption generator,” in Proc. IEEE Conf. Comput. Vis. Pattern Recognit. (CVPR), 2015, pp. 3156–3164.",
    "A. Karpathy and L. Fei-Fei, “Deep visual-semantic alignments for generating image descriptions,” in Proc. IEEE CVPR, 2015, pp. 3128–3137.",
    "K. Xu et al., “Show, attend and tell: Neural image caption generation with visual attention,” in Proc. Int. Conf. Mach. Learn. (ICML), 2015, pp. 2048–2057.",
    "P. Anderson et al., “Bottom-up and top-down attention for image captioning and visual question answering,” in Proc. IEEE CVPR, 2018, pp. 6077–6086.",
    "A. Vaswani et al., “Attention is all you need,” in Proc. Adv. Neural Inf. Process. Syst. (NeurIPS), 2017, pp. 5998–6008.",
    "M. Cornia, M. Stefanini, L. Baraldi, and R. Cucchiara, “Meshed-memory transformer for image captioning,” in Proc. IEEE/CVF CVPR, 2020, pp. 10578–10587.",
    "X. Li et al., “Oscar: Object-semantics aligned pre-training for vision-language tasks,” in Proc. ECCV, 2020, pp. 121–137.",
    "A. Dosovitskiy et al., “An image is worth 16x16 words: Transformers for image recognition at scale,” in Proc. Int. Conf. Learn. Represent. (ICLR), 2021.",
    "A. Radford et al., “Learning transferable visual models from natural language supervision,” in Proc. ICML, 2021, pp. 8748–8763.",
    "J. Wang et al., “GIT: A generative image-to-text transformer for vision and language,” Trans. Mach. Learn. Res., 2022.",
    "J. Li, D. Li, C. Xiong, and S. Hoi, “BLIP: Bootstrapping language-image pre-training for unified vision-language understanding and generation,” in Proc. ICML, 2022, pp. 12888–12900.",
    "J. Li, D. Li, S. Savarese, and S. Hoi, “BLIP-2: Bootstrapping language-image pre-training with frozen image encoders and large language models,” in Proc. ICML, 2023, pp. 19730–19742.",
    "Q. H. Lam, Q. D. Le, V. K. Nguyen, and N. L.-T. Nguyen, “UIT-ViIC: A dataset for the first evaluation on Vietnamese image captioning,” in Proc. Int. Conf. Comput. Collective Intell. (ICCCI), 2020, pp. 730–742.",
    "T.-Y. Lin et al., “Microsoft COCO: Common objects in context,” in Proc. ECCV, 2014, pp. 740–755.",
    "M. Hodosh, P. Young, and J. Hockenmaier, “Framing image description as a ranking task: Data, models and evaluation metrics,” J. Artif. Intell. Res., vol. 47, pp. 853–899, 2013.",
    "A. Holtzman, J. Buys, L. Du, M. Forbes, and Y. Choi, “The curious case of neural text degeneration,” in Proc. ICLR, 2020.",
    "C. Raffel et al., “Exploring the limits of transfer learning with a unified text-to-text transformer,” J. Mach. Learn. Res., vol. 21, no. 140, pp. 1–67, 2020.",
    "C. Ngo et al., “MTet: Multi-domain translation for English and Vietnamese,” arXiv preprint, 2022.",
    "K. Papineni, S. Roukos, T. Ward, and W.-J. Zhu, “BLEU: A method for automatic evaluation of machine translation,” in Proc. Annu. Meeting Assoc. Comput. Linguistics (ACL), 2002, pp. 311–318.",
    "S. Banerjee and A. Lavie, “METEOR: An automatic metric for MT evaluation with improved correlation with human judgments,” in Proc. ACL Workshop Intrinsic Extrinsic Eval. Measures MT Summarization, 2005, pp. 65–72.",
    "R. Vedantam, C. L. Zitnick, and D. Parikh, “CIDEr: Consensus-based image description evaluation,” in Proc. IEEE CVPR, 2015, pp. 4566–4575.",
    "A. Paszke et al., “PyTorch: An imperative style, high-performance deep learning library,” in Proc. NeurIPS, 2019, pp. 8024–8035.",
    "T. Wolf et al., “Transformers: State-of-the-art natural language processing,” in Proc. Conf. Empirical Methods Natural Lang. Process.: Syst. Demonstrations (EMNLP), 2020, pp. 38–45.",
    "W3C, “Web Content Accessibility Guidelines (WCAG) 2.1,” W3C Recommendation, Jun. 2018.",
    "Tài liệu tổng hợp từ AI: Claude (Anthropic), hỗ trợ viết mã nguồn và soạn thảo bản nháp các mục 1, 3, 4, 5, 6 của báo cáo, 2026.",
]
for i, ref in enumerate(refs, 1):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Cm(1)
    p.paragraph_format.first_line_indent = Cm(-1)
    p.add_run(f"[{i}]\t{ref}")
TODO("Kiểm tra lại từng tài liệu (năm, số trang) trên trang của nhà xuất bản/hội nghị trước khi nộp. Tài liệu [23] là bản arXiv (chưa bình duyệt) nhưng là nguồn gốc của mô hình envit5 – hỏi giảng viên nếu cần thay thế.")

# ---------------------------------------------------------------- số trang
footer = doc.sections[0].footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
add_field(footer, "PAGE", "1")
doc.sections[0].different_first_page_header_footer = True

doc.save(OUT)
print("Đã tạo:", OUT)
