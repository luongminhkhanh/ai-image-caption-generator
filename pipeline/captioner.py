"""Bước 3 - Mô hình Image Captioning: BLIP phân tích ảnh và sinh câu mô tả (tiếng Anh)."""
import re
import threading

import torch
from PIL import Image
from transformers import BlipForConditionalGeneration, BlipProcessor

import config

# BLIP-large hay sinh ra các từ "rác" như "arafed", "araffe"... -> loại bỏ.
_NOISE_WORDS = re.compile(
    r"\b(araf+e?d?|arafe|araffe|arafed|arrafed|there is|there are)\b\s*", re.IGNORECASE)


def clean_caption(text: str) -> str:
    text = _NOISE_WORDS.sub("", text)
    text = re.sub(r"\b(\w+)( \1\b)+", r"\1", text)          # bỏ từ lặp liên tiếp
    text = re.sub(r"\s+", " ", text).strip(" ,.")
    return text


def to_sentence(text: str) -> str:
    text = text.strip()
    if not text:
        return ""
    text = text[0].upper() + text[1:]
    return text if text.endswith((".", "!", "?")) else text + "."


class BlipCaptioner:
    def __init__(self, model_name: str = config.CAPTION_MODEL, device: str | None = None):
        self.model_name = model_name
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self._lock = threading.Lock()
        self.processor = None
        self.model = None

    def load(self):
        if self.model is None:
            self.processor = BlipProcessor.from_pretrained(self.model_name, use_fast=False)
            self.dtype = torch.float16 if self.device == "cuda" else getattr(torch, config.CPU_DTYPE)
            self.model = BlipForConditionalGeneration.from_pretrained(
                self.model_name, dtype=self.dtype, low_cpu_mem_usage=True).to(self.device).eval()
        return self

    @torch.inference_mode()
    def _generate(self, image: Image.Image, prompt: str | None = None, **gen_kwargs) -> list[str]:
        if prompt:
            inputs = self.processor(images=image, text=prompt, return_tensors="pt")
        else:
            inputs = self.processor(images=image, return_tensors="pt")
        inputs = {k: v.to(self.device) for k, v in inputs.items()}
        inputs["pixel_values"] = inputs["pixel_values"].to(self.dtype)

        with self._lock:
            out = self.model.generate(**inputs, max_new_tokens=config.MAX_NEW_TOKENS, **gen_kwargs)
        texts = self.processor.batch_decode(out, skip_special_tokens=True)
        if prompt:   # BLIP có điều kiện trả về cả prompt ở đầu câu
            texts = [t[len(prompt):] if t.lower().startswith(prompt.lower()) else t for t in texts]
        return [clean_caption(t) for t in texts]

    def caption(self, image: Image.Image, num_alternatives: int = config.NUM_ALTERNATIVES) -> dict:
        """Sinh mô tả chính, mô tả hậu cảnh và một số câu thay thế."""
        self.load()

        # (a) Câu mô tả chính: beam search -> câu ổn định, chính xác nhất.
        main = self._generate(image, num_beams=config.NUM_BEAMS,
                              repetition_penalty=1.3, length_penalty=1.0)[0]

        # (b) Mô tả hậu cảnh: sinh có điều kiện với prompt "in the background,".
        background = self._generate(image, prompt=config.BACKGROUND_PROMPT,
                                    num_beams=config.NUM_BEAMS, repetition_penalty=1.3)[0]

        # (c) Các câu thay thế: nucleus sampling -> đa dạng hơn.
        alternatives = []
        if num_alternatives > 0:
            samples = self._generate(image, do_sample=True, top_p=0.9, temperature=0.8,
                                     num_return_sequences=num_alternatives * 2)
            seen = {main.lower()}
            for s in samples:
                if s and s.lower() not in seen:
                    seen.add(s.lower())
                    alternatives.append(to_sentence(s))
                if len(alternatives) >= num_alternatives:
                    break

        sentences = [to_sentence(main)]
        if background and not self._is_redundant(background, main):
            sentences.append(to_sentence(self._background_sentence(background)))

        return {
            "main": to_sentence(main),
            "background": to_sentence(background) if background else "",
            "description": " ".join(sentences),
            "sentences": sentences,
            "alternatives": alternatives,
        }

    @staticmethod
    def _background_sentence(bg: str) -> str:
        """Ghép câu hậu cảnh cho tự nhiên: "a mountain" -> "In the background is a mountain"."""
        words = bg.lower().split()
        has_verb = any(w in {"is", "are", "was", "were"} or w.endswith("ing") for w in words)
        if not has_verb:
            verb = "are" if words and words[-1].endswith("s") and words[0] not in {"a", "an"} else "is"
            return f"In the background {verb} {bg}"
        return f"In the background, {bg}"

    @staticmethod
    def _is_redundant(background: str, main: str) -> bool:
        """Bỏ câu hậu cảnh nếu nó gần như lặp lại câu chính."""
        b, m = set(background.lower().split()), set(main.lower().split())
        if len(b) < 2:
            return True
        return len(b & m) / len(b) > 0.8
