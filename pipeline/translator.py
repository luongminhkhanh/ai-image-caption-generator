"""Bước 4 - Xử lý ngôn ngữ: dịch câu mô tả từ tiếng Anh sang tiếng Việt."""
import re
import threading

import torch
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

import config


class Translator:
    """Dịch Anh -> Việt bằng mô hình seq2seq chạy offline.

    Hỗ trợ:
      * VietAI/envit5-translation  (đầu vào "en: ...", đầu ra "vi: ...")
      * Helsinki-NLP/opus-mt-en-vi (MarianMT)
    """

    def __init__(self, model_name: str = config.TRANSLATION_MODEL, device: str | None = None):
        self.model_name = model_name
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.is_envit5 = "envit5" in model_name.lower()
        self._lock = threading.Lock()
        self.tokenizer = None
        self.model = None

    def load(self):
        if self.model is None:
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            dtype = torch.float16 if self.device == "cuda" else getattr(torch, config.CPU_DTYPE)
            self.model = AutoModelForSeq2SeqLM.from_pretrained(
                self.model_name, dtype=dtype, low_cpu_mem_usage=True).to(self.device).eval()
        return self

    @torch.inference_mode()
    def translate(self, texts: list[str]) -> list[str]:
        """Dịch một danh sách câu tiếng Anh (dịch theo lô)."""
        texts = [t for t in texts]
        if not texts:
            return []
        self.load()
        inputs = [f"en: {t}" if self.is_envit5 else t for t in texts]
        batch = self.tokenizer(inputs, return_tensors="pt", padding=True, truncation=True,
                               max_length=256).to(self.device)
        with self._lock:
            out = self.model.generate(**batch, max_new_tokens=256, num_beams=4)
        results = self.tokenizer.batch_decode(out, skip_special_tokens=True)
        return [self._postprocess(r) for r in results]

    @staticmethod
    def _postprocess(text: str) -> str:
        text = re.sub(r"^\s*vi\s*:\s*", "", text)      # envit5 thêm tiền tố "vi: "
        text = re.sub(r"\s+", " ", text).strip()
        if text:
            text = text[0].upper() + text[1:]
            if not text.endswith((".", "!", "?")):
                text += "."
        return text
