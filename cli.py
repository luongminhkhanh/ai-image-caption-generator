"""Chạy pipeline từ dòng lệnh.

Ví dụ:
    python cli.py samples/dog.jpg
    python cli.py anh1.png anh2.jpg --lang en --alternatives 0
"""
import argparse
import json
import sys

import config  # noqa: F401  (đặt thư mục cache/tạm trên ổ D trước tiên)
from pipeline import CaptionPipeline, PreprocessError


def main():
    parser = argparse.ArgumentParser(description="AI Image Caption Generator (BLIP + dịch Anh-Việt)")
    parser.add_argument("images", nargs="+", help="Đường dẫn ảnh JPG/PNG")
    parser.add_argument("--lang", choices=["vi", "en"], default="vi", help="Ngôn ngữ kết quả")
    parser.add_argument("--alternatives", type=int, default=3, help="Số câu mô tả thay thế")
    parser.add_argument("--json", action="store_true", help="In toàn bộ kết quả dạng JSON")
    args = parser.parse_args()

    sys.stdout.reconfigure(encoding="utf-8")
    pipe = CaptionPipeline()

    for path in args.images:
        try:
            with open(path, "rb") as f:
                out = pipe.run(f.read(), language=args.lang, num_alternatives=args.alternatives)
        except (OSError, PreprocessError) as exc:
            print(f"[!] {path}: {exc}")
            continue

        if args.json:
            print(json.dumps(out, ensure_ascii=False, indent=2))
            continue

        print(f"\n=== {path} ===")
        for i, step in enumerate(out["steps"], 1):
            print(f"  {i}. {step['name']:<26} {step['ms']:>6} ms  {step['detail']}")
        print(f"\nMô tả: {out['description']}")
        if args.lang == "vi":
            print(f"(EN)  {out['result']['english']['description']}")
        alts = out["result"].get("vietnamese", out["result"]["english"])["alternatives"]
        for a in alts:
            print(f"  - {a}")
        print(f"Tổng thời gian: {out['total_ms']} ms")


if __name__ == "__main__":
    main()
