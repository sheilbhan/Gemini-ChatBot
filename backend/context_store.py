from typing import Dict, Any


class ChatStore:
    """
    In-memory store for chat sessions.
    NOT for production use; data is lost on process restart.
    """

    def __init__(self) -> None:
        self._chats: Dict[str, Dict[str, Any]] = {}

    def get_or_create(self, chat_id: str) -> Dict[str, Any]:
        if chat_id not in self._chats:
            self._chats[chat_id] = {
                "messages": [],
                "documents": [],  # List of {"text": str}
                "images": [],  # List of {"bytes": bytes, "mime_type": str, "from_pdf": bool}
            }
        return self._chats[chat_id]

    def append_message(self, chat_id: str, role: str, content: str) -> None:
        state = self.get_or_create(chat_id)
        state["messages"].append({"role": role, "content": content})

    def append_doc_text(self, chat_id: str, text: str) -> None:
        """Append a new document to the chat's document list."""
        state = self.get_or_create(chat_id)
        state["documents"].append({"text": text})

    def append_image(self, chat_id: str, image_bytes: bytes, mime_type: str, from_pdf: bool = False) -> None:
        """Append a new image to the chat's image list.
        
        Args:
            chat_id: Chat session ID
            image_bytes: Image data
            mime_type: MIME type (e.g., "image/jpeg")
            from_pdf: True if this image came from a PDF conversion (for OCR)
        """
        state = self.get_or_create(chat_id)
        state["images"].append({
            "bytes": image_bytes,
            "mime_type": mime_type,
            "from_pdf": from_pdf
        })

    def reset(self, chat_id: str) -> None:
        self._chats[chat_id] = {
            "messages": [],
            "documents": [],
            "images": [],
        }


chat_store = ChatStore()


