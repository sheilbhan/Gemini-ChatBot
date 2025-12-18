import os
from typing import List, Dict, Any, Optional

import google.generativeai as genai
from dotenv import load_dotenv


GEMINI_MODEL = "gemini-2.5-flash"


def _configure_client() -> None:
    # Load environment variables from a .env file if present
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY environment variable is not set")
    genai.configure(api_key=api_key)


def generate_chat_response(
    messages: List[Dict[str, str]],
    documents: Optional[List[Dict[str, str]]] = None,
    images: Optional[List[Dict[str, Any]]] = None,
) -> str:
    """
    Call Gemini with prior messages, optional list of documents, and optional list of images.
    Returns the assistant's reply text.
    """
    _configure_client()

    # Build content parts for multimodal request
    content_parts: List[Any] = []

    # System-style instruction
    system_instruction = (
        "You are a helpful assistant inside a small demo chatbot. "
        "Use the conversation history and any uploaded documents or images "
        "to answer the user's latest question. If the user asks about "
        "earlier uploads and none exist, say so clearly."
    )
    content_parts.append(system_instruction)

    # Include conversation messages as plain text
    for msg in messages:
        role = msg.get("role", "user")
        prefix = "User: " if role == "user" else "Assistant: "
        content_parts.append(prefix + msg.get("content", ""))

    # Attach all document texts if available
    if documents and len(documents) > 0:
        doc_texts = []
        for idx, doc in enumerate(documents, 1):
            doc_text = doc.get("text", "")
            if doc_text:
                doc_texts.append(f"Document {idx}:\n{doc_text}")
        if doc_texts:
            content_parts.append("Uploaded Documents:\n" + "\n\n---\n\n".join(doc_texts))

    # Separate PDF-origin images from user-uploaded images
    pdf_images = []
    user_images = []
    if images and len(images) > 0:
        for img in images:
            if img.get("from_pdf", False):
                pdf_images.append(img)
            else:
                user_images.append(img)

    # Attach PDF-converted images first (these are document pages)
    if pdf_images:
        content_parts.append(f"Document pages (from PDF, {len(pdf_images)} page(s)):")
        for img in pdf_images:
            content_parts.append(
                {
                    "mime_type": img["mime_type"],
                    "data": img["bytes"],
                }
            )

    # Attach user-uploaded images separately
    if user_images:
        if len(user_images) == 1:
            content_parts.append("Uploaded image:")
        else:
            content_parts.append(f"Uploaded images ({len(user_images)}):")
        for img in user_images:
            content_parts.append(
                {
                    "mime_type": img["mime_type"],
                    "data": img["bytes"],
                }
            )

    model = genai.GenerativeModel(GEMINI_MODEL)

    response = model.generate_content(content_parts)
    # response.text is the simplest way to get the answer
    return getattr(response, "text", "").strip() or "I could not generate a response."


