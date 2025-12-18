import os
import io
from typing import Tuple, List

from flask import Flask, request, jsonify

from context_store import chat_store

try:
    from pypdf import PdfReader
except ImportError:  # pragma: no cover - runtime-only dependency
    PdfReader = None  # type: ignore

try:
    from pdf2image import convert_from_bytes
    from PIL import Image
    PDF2IMAGE_AVAILABLE = True
except ImportError:
    PDF2IMAGE_AVAILABLE = False


def _extract_text_from_pdf(file_stream) -> str:
    if PdfReader is None:
        raise RuntimeError("pypdf is not installed. Install it to support PDF extraction.")
    reader = PdfReader(file_stream)
    texts = []
    for page in reader.pages:
        try:
            texts.append(page.extract_text() or "")
        except Exception:
            continue
    return "\n".join(texts)


def _convert_pdf_to_images(pdf_bytes: bytes) -> List[bytes]:
    """
    Convert PDF pages to JPEG images.
    Returns a list of image bytes (JPEG format).
    """
    if not PDF2IMAGE_AVAILABLE:
        raise RuntimeError(
            "pdf2image is not installed. Install it with: pip install pdf2image Pillow. "
            "Also install poppler-utils: https://github.com/Belval/pdf2image#installation"
        )
    
    # Convert PDF to PIL Images
    images = convert_from_bytes(pdf_bytes, dpi=200, fmt='jpeg')
    
    # Convert PIL Images to bytes
    image_bytes_list = []
    for img in images:
        img_byte_arr = io.BytesIO()
        img.save(img_byte_arr, format='JPEG', quality=85)
        img_byte_arr.seek(0)
        image_bytes_list.append(img_byte_arr.read())
    
    return image_bytes_list


def _allowed_document(filename: str, mimetype: str) -> bool:
    ext = os.path.splitext(filename.lower())[1]
    if ext in {".txt", ".pdf"}:
        return True
    if mimetype in {"text/plain", "application/pdf"}:
        return True
    return False


def _allowed_image(filename: str, mimetype: str) -> bool:
    ext = os.path.splitext(filename.lower())[1]
    if ext in {".png", ".jpg", ".jpeg"}:
        return True
    if mimetype in {"image/png", "image/jpeg"}:
        return True
    return False


def _get_chat_id_from_form() -> Tuple[str, str]:
    chat_id = request.form.get("chatId")
    if not chat_id:
        raise ValueError("chatId is required")
    return chat_id, chat_id


def register_upload_routes(app: Flask) -> None:
    @app.route("/api/upload/document", methods=["POST"])
    def upload_document():
        try:
            chat_id = request.form.get("chatId")
            if not chat_id:
                return jsonify({"error": "chatId is required"}), 400

            if "file" not in request.files:
                return jsonify({"error": "file is required"}), 400

            file = request.files["file"]
            if file.filename == "":
                return jsonify({"error": "Empty filename"}), 400

            if not _allowed_document(file.filename, file.mimetype):
                return jsonify({"error": "Unsupported document type"}), 400

            ext = os.path.splitext(file.filename.lower())[1]
            if ext == ".pdf" or file.mimetype == "application/pdf":
                # Read PDF bytes (we may need them for image conversion)
                pdf_bytes = file.read()
                
                # Try text extraction first
                text = _extract_text_from_pdf(io.BytesIO(pdf_bytes))
                text_length = len(text.strip())
                
                # If text extraction failed or returned very little text, treat as image-based PDF
                # Threshold: less than 50 characters suggests it's likely a scanned/image PDF
                if text_length < 50 and PDF2IMAGE_AVAILABLE:
                    try:
                        # Convert PDF pages to images
                        image_bytes_list = _convert_pdf_to_images(pdf_bytes)
                        
                        # Store each page as an image (Gemini can read text from images)
                        # Mark these as coming from PDF so we can label them appropriately
                        for img_bytes in image_bytes_list:
                            chat_store.append_image(chat_id, image_bytes=img_bytes, mime_type="image/jpeg", from_pdf=True)
                        
                        # Return status indicating it was processed as images
                        return jsonify(
                            {
                                "chatId": chat_id,
                                "ok": True,
                                "docTextPreview": f"PDF converted to {len(image_bytes_list)} image(s) for OCR processing",
                                "docTextLength": 0,
                                "processedAsImages": True,
                            }
                        )
                    except Exception as img_err:
                        # If image conversion fails, fall back to storing empty text
                        # User will see "Document text seems empty" but at least it won't crash
                        text = ""
                else:
                    # Store extracted text normally
                    chat_store.append_doc_text(chat_id, text)
            else:
                # Treat as plain text
                text = file.read().decode("utf-8", errors="ignore")
                chat_store.append_doc_text(chat_id, text)

            preview = text[:300] if text else ""
            length = len(text or "")
            return jsonify(
                {
                    "chatId": chat_id,
                    "ok": True,
                    "docTextPreview": preview,
                    "docTextLength": length,
                }
            )
        except Exception as e:
            return jsonify({"error": "Failed to process document", "detail": str(e)}), 500

    @app.route("/api/upload/image", methods=["POST"])
    def upload_image():
        try:
            chat_id = request.form.get("chatId")
            if not chat_id:
                return jsonify({"error": "chatId is required"}), 400

            if "file" not in request.files:
                return jsonify({"error": "file is required"}), 400

            file = request.files["file"]
            if file.filename == "":
                return jsonify({"error": "Empty filename"}), 400

            if not _allowed_image(file.filename, file.mimetype):
                return jsonify({"error": "Unsupported image type"}), 400

            image_bytes = file.read()
            chat_store.append_image(chat_id, image_bytes=image_bytes, mime_type=file.mimetype)

            return jsonify(
                {
                    "chatId": chat_id,
                    "ok": True,
                }
            )
        except Exception as e:
            return jsonify({"error": "Failed to process image", "detail": str(e)}), 500


