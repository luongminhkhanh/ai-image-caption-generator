# Mô hình sử dụng: kiến trúc, số tham số và cách vận hành

> Dự án **không tự huấn luyện (train) mô hình**. Hệ thống ghép hai mô hình đã được huấn luyện sẵn
> (pretrained, tải từ Hugging Face) thành một pipeline suy luận (inference).

| Mô hình | Nhiệm vụ | Số tham số | Nguồn huấn luyện |
|---|---|---|---|
| `Salesforce/blip-image-captioning-base` (BLIP-base) | Ảnh → câu mô tả tiếng Anh | **247,4 triệu** | Pretrain ~129 triệu cặp ảnh–văn bản, fine-tune trên COCO Captions |
| `VietAI/envit5-translation` (T5) | Dịch Anh → Việt | **275,1 triệu** | Dữ liệu song ngữ Anh–Việt |

Tổng ≈ **522 triệu tham số** (đếm từ file `model.safetensors`). Chạy ở dạng bfloat16, mỗi mô hình ≈ 0,5 GB RAM.

## 1. BLIP-base

```
Ảnh 384×384 → 24×24 = 576 patch 16×16 + 1 token [CLS]
   ▼
Vision Encoder: ViT-B/16 — 12 lớp, hidden 768, 12 head        (~86M)
   ▼  577 vector đặc trưng × 768 chiều (qua cross-attention)
Text Decoder: BERT-base — 12 lớp                                (~137M)
   • causal self-attention (chỉ nhìn các từ đã sinh)
   • cross-attention vào đặc trưng ảnh
   • feed-forward
LM head: 768 → 30 524 từ                                        (~24M)
   ▼
"a brown bear sitting on a dead tree"
```

| Thành phần | Tham số |
|---|---|
| `text_decoder.bert` | 137,3M |
| `vision_model.encoder` | 85,1M |
| `text_decoder.cls` (LM head) | 24,1M |
| `vision_model.embeddings` | 1,0M |

Mục tiêu pretrain của BLIP: **ITC** (đối sánh tương phản ảnh–văn bản), **ITM** (phân loại khớp/không khớp),
**LM** (sinh câu — nhánh dùng trong dự án), cùng kỹ thuật **CapFilt** sinh và lọc caption để làm sạch dữ liệu web.

## 2. envit5 (T5 Encoder–Decoder)

| Thông số | Giá trị |
|---|---|
| Encoder / Decoder | 12 / 12 lớp (85,0M / 113,3M) |
| d_model / head / d_ff | 768 / 12 / 2048 |
| Từ vựng (SentencePiece) | 50 048 |
| Embedding dùng chung / LM head | 38,4M / 38,4M |

Đầu vào có tiền tố `en: `, đầu ra có tiền tố `vi: ` (được loại bỏ khi hậu xử lý).

## 3. Cách vận hành khi xử lý một ảnh

1. **Tiền xử lý** — sửa xoay EXIF, chuyển RGB, thu nhỏ ≤ 512 px, resize 384×384 và chuẩn hoá mean/std.
2. **Vision Encoder** chạy một lần → 577 vector đặc trưng.
3. **Text Decoder** sinh câu từng token (autoregressive), chạy ba lần:
   - Beam search (5 beam, repetition_penalty 1.3) → câu chính;
   - Prompt có điều kiện `"in the background,"` → câu mô tả nền;
   - Nucleus sampling (top_p 0.9, temperature 0.8) → các câu thay thế.
4. **Hậu xử lý** — bỏ từ lỗi "arafed", từ lặp; bỏ câu nền nếu trùng > 80% từ với câu chính.
5. **Dịch** — envit5 dịch theo batch, beam search 4.
6. **Kết quả** — trả về giao diện web kèm thời gian từng bước
   (ví dụ trên CPU i5-1135G7: tiền xử lý ~0,1 s, BLIP ~11 s, dịch ~2,5 s).
