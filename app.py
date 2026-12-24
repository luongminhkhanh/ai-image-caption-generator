"""Web app AI Image Caption Generator (Flask).

Chạy:  python app.py   rồi mở http://127.0.0.1:5000
"""
import os
import threading
import traceback

from flask import Flask, jsonify, render_template, request

import config
from pipeline import CaptionPipeline, PreprocessError

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = config.MAX_FILE_SIZE_MB * 1024 * 1024

pipeline = CaptionPipeline()
_state = {"ready": False, "error": None}


def _load_models():
    try:
        print(f"[*] Đang tải mô hình captioning: {config.CAPTION_MODEL}")
        pipeline.captioner.load()
        print(f"[*] Đang tải mô hình dịch: {config.TRANSLATION_MODEL}")
        pipeline.translator.load()
        _state["ready"] = True
        print("[✓] Mô hình đã sẵn sàng.")
    except Exception as exc:  # noqa: BLE001
        _state["error"] = str(exc)
        traceback.print_exc()


@app.get("/")
def index():
    return render_template("index.html", max_mb=config.MAX_FILE_SIZE_MB)


@app.get("/api/status")
def status():
    return jsonify({**_state, "models": {"captioning": config.CAPTION_MODEL,
                                         "translation": config.TRANSLATION_MODEL}})


@app.post("/api/caption")
def caption():
    file = request.files.get("image")
    if file is None or file.filename == "":
        return jsonify({"error": "Vui lòng chọn một ảnh JPG hoặc PNG."}), 400
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in config.ALLOWED_EXTENSIONS:
        return jsonify({"error": "Chỉ hỗ trợ ảnh JPG hoặc PNG."}), 400
    if _state["error"]:
        return jsonify({"error": f"Lỗi tải mô hình: {_state['error']}"}), 500

    language = request.form.get("language", "vi")
    language = language if language in ("vi", "en") else "vi"
    try:
        num_alt = max(0, min(5, int(request.form.get("alternatives", config.NUM_ALTERNATIVES))))
    except ValueError:
        num_alt = config.NUM_ALTERNATIVES

    try:
        result = pipeline.run(file.read(), language=language, num_alternatives=num_alt)
    except PreprocessError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception as exc:  # noqa: BLE001
        traceback.print_exc()
        return jsonify({"error": f"Lỗi xử lý: {exc}"}), 500
    return jsonify(result)


@app.errorhandler(413)
def too_large(_):
    return jsonify({"error": f"Ảnh vượt quá {config.MAX_FILE_SIZE_MB} MB."}), 413


if __name__ == "__main__":
    threading.Thread(target=_load_models, daemon=True).start()
    print(f"[*] Mở trình duyệt tại http://{config.HOST}:{config.PORT}")
    app.run(host=config.HOST, port=config.PORT, debug=False, threaded=True)
