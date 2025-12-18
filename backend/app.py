import os
import uuid

from flask import Flask, request, jsonify
from flask_cors import CORS

from context_store import chat_store
from gemini_client import generate_chat_response


def create_app() -> Flask:
    app = Flask(__name__)

    # Allow frontend dev server (Vite default port 5173) and others in dev
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    @app.route("/api/health", methods=["GET"])
    def health():
        return jsonify({"status": "ok"}), 200

    @app.route("/api/chat/new", methods=["POST"])
    def new_chat():
        chat_id = str(uuid.uuid4())
        chat_store.reset(chat_id)
        return jsonify({"chatId": chat_id})

    @app.route("/api/chat/send", methods=["POST"])
    def send_message():
        data = request.get_json(force=True, silent=True) or {}
        chat_id = data.get("chatId")
        message = data.get("message")

        if not chat_id:
            return jsonify({"error": "chatId is required"}), 400
        if not message:
            return jsonify({"error": "message is required"}), 400

        state = chat_store.get_or_create(chat_id)
        chat_store.append_message(chat_id, role="user", content=message)

        try:
            reply_text = generate_chat_response(
                messages=state["messages"],
                documents=state.get("documents", []),
                images=state.get("images", []),
            )
        except Exception as e:
            # In a real app, log the exception
            return jsonify({"error": "Failed to generate response", "detail": str(e)}), 500

        chat_store.append_message(chat_id, role="assistant", content=reply_text)
        updated_state = chat_store.get_or_create(chat_id)

        return jsonify(
            {
                "chatId": chat_id,
                "messages": updated_state["messages"],
            }
        )

    # File upload endpoints implemented in separate module to keep app.py focused
    from upload_routes import register_upload_routes

    register_upload_routes(app)

    return app


if __name__ == "__main__":
    # For local development only
    port = int(os.environ.get("PORT", "5000"))
    app = create_app()
    app.run(host="0.0.0.0", port=port, debug=True)


