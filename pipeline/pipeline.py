"""Ghép các bước thành pipeline hoàn chỉnh:

Ảnh đầu vào -> Tiền xử lý -> BLIP Captioning -> Dịch sang tiếng Việt -> Kết quả
"""
import time

import config
from .captioner import BlipCaptioner
from .preprocessing import ImagePreprocessor
from .translator import Translator


class CaptionPipeline:
    def __init__(self, caption_model: str = config.CAPTION_MODEL,
                 translation_model: str = config.TRANSLATION_MODEL):
        self.preprocessor = ImagePreprocessor()
        self.captioner = BlipCaptioner(caption_model)
        self.translator = Translator(translation_model)

    def load_models(self):
        self.captioner.load()
        self.translator.load()
        return self

    def run(self, image_bytes: bytes, language: str = "vi",
            num_alternatives: int = config.NUM_ALTERNATIVES) -> dict:
        steps = []
        t_total = time.perf_counter()

        # Bước 1: Ảnh đầu vào
        steps.append({"name": "Ảnh đầu vào", "detail": f"{len(image_bytes) / 1024:.1f} KB",
                      "ms": 0})

        # Bước 2: Tiền xử lý
        t = time.perf_counter()
        pre = self.preprocessor.process(image_bytes)
        info = pre.info
        steps.append({
            "name": "Tiền xử lý ảnh",
            "detail": (f"{info['format']} {info['original_size'][0]}x{info['original_size'][1]} "
                       f"({info['original_mode']}) → RGB {info['processed_size'][0]}x"
                       f"{info['processed_size'][1]} → tensor {'x'.join(map(str, info['model_input_shape']))}"),
            "ms": _ms(t),
        })

        # Bước 3: BLIP sinh câu mô tả tiếng Anh
        t = time.perf_counter()
        cap = self.captioner.caption(pre.image, num_alternatives=num_alternatives)
        steps.append({"name": "Mô hình Image Captioning",
                      "detail": f"BLIP: \"{cap['description']}\"", "ms": _ms(t)})

        # Bước 4: Dịch sang tiếng Việt (nếu cần)
        result = {
            "english": {
                "description": cap["description"],
                "sentences": cap["sentences"],
                "alternatives": cap["alternatives"],
            }
        }
        t = time.perf_counter()
        if language == "vi":
            to_translate = cap["sentences"] + cap["alternatives"]
            translated = self.translator.translate(to_translate)
            n = len(cap["sentences"])
            vi_sentences, vi_alts = translated[:n], translated[n:]
            result["vietnamese"] = {
                "description": " ".join(vi_sentences),
                "sentences": vi_sentences,
                "alternatives": vi_alts,
            }
            steps.append({"name": "Xử lý ngôn ngữ", "detail": "Dịch tiếng Anh → tiếng Việt",
                          "ms": _ms(t)})
        else:
            steps.append({"name": "Xử lý ngôn ngữ", "detail": "Giữ nguyên tiếng Anh", "ms": 0})

        # Bước 5: Kết quả
        final = result.get("vietnamese", result["english"])
        steps.append({"name": "Kết quả mô tả ảnh",
                      "detail": f"{len(final['sentences'])} câu mô tả chính, "
                                f"{len(final['alternatives'])} câu thay thế",
                      "ms": 0})

        return {
            "language": language,
            "description": final["description"],
            "result": result,
            "image_info": info,
            "steps": steps,
            "total_ms": _ms(t_total),
            "models": {"captioning": self.captioner.model_name,
                       "translation": self.translator.model_name},
        }


def _ms(start: float) -> int:
    return int((time.perf_counter() - start) * 1000)
