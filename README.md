# Gemini Chatbot (Flask + React)

Minimal web-based chatbot using Google's Gemini API with support for:
- Text conversation with basic context
- PDF/TXT document upload (used as context)
- PNG/JPG image upload (used as visual context)
- In-memory per-chat state and **New Chat** reset

> This is a simple demo – no database, no authentication, and all state is in memory only.

## 1. Prerequisites

- **Python** 3.9+ (for the backend)
- **Node.js** 18+ and **npm** (for the frontend)
- A **Gemini API key**
  - Create one in the Google AI Studio (Gemini) console.
  - Set it as an environment variable `GEMINI_API_KEY`.
- **poppler-utils** (for PDF to image conversion, used for OCR fallback)
  - **Windows**: Download from [poppler-windows releases](https://github.com/oschwartz10612/poppler-windows/releases/) and add to PATH
  - **macOS**: `brew install poppler`
  - **Linux (Ubuntu/Debian)**: `sudo apt-get install poppler-utils`
  - **Linux (Fedora)**: `sudo dnf install poppler-utils`

## 2. Backend (Flask) Setup

From the repo root:

```bash
cd backend
python -m venv venv
venv\Scripts\activate  # On Windows PowerShell
# or on macOS/Linux: source venv/bin/activate

pip install -r requirements.txt
```

Set your Gemini API key using a `.env` file (recommended) **or** environment variable.

### Option A: `.env` file (recommended)

Create a new file named `.env` inside the `backend` folder with:

```text
GEMINI_API_KEY=YOUR_API_KEY_HERE
```

The backend automatically loads this file using `python-dotenv`.

### Option B: environment variable

```bash
# PowerShell
$env:GEMINI_API_KEY="YOUR_API_KEY_HERE"

# macOS/Linux (bash/zsh)
export GEMINI_API_KEY="YOUR_API_KEY_HERE"
```

Then run the Flask backend:

```bash
python app.py
```

By default, it listens on `http://localhost:5000`.

### Backend API Endpoints

- `POST /api/chat/new`  
  Returns a fresh `chatId` and clears any previous context.

- `POST /api/chat/send`  
  JSON body:
  ```json
  { "chatId": "string", "message": "string" }
  ```
  Returns:
  ```json
  { "chatId": "string", "messages": [ { "role": "user|assistant", "content": "..." } ] }
  ```

- `POST /api/upload/document`  
  `multipart/form-data` fields:
  - `chatId`: string
  - `file`: PDF or TXT

- `POST /api/upload/image`  
  `multipart/form-data` fields:
  - `chatId`: string
  - `file`: PNG/JPG image

All state (`messages`, document text, and image bytes) is stored in memory under the given `chatId` and lost on server restart.

## 3. Frontend (React + Vite + TypeScript) Setup

In a new terminal, from the repo root:

```bash
cd frontend
npm install
npm run dev
```

The app runs on `http://localhost:5173` by default.

The frontend is configured (in `src/api.ts`) to talk to the backend at `http://localhost:5000`.  
If you change the backend port, update `BASE_URL` there.

## 4. Using the Chatbot

1. **Start both servers**
   - Backend: `python app.py` (port 5000)
   - Frontend: `npm run dev` (port 5173)
2. Open the frontend in your browser: `http://localhost:5173`.

### Example 1: Document Q&A

1. Click **Document (PDF/TXT)** and upload `notes.pdf` (or a `.txt` file).  
   - The backend extracts the text (using `pypdf` for PDFs).
   - **For image-based/scanned PDFs**: If text extraction returns little or no text, the PDF pages are automatically converted to images and sent to Gemini (which can read text from images via its vision capabilities).
2. In the text input, type:  
   `Summarize the document.` and click **Send**.
3. The bot responds with a summary using:
   - Chat history
   - Extracted document text (or images for scanned PDFs)
4. Then ask:  
   `What was the third point mentioned?`

The answer should reflect the document context and previous question.

### Example 2: Image Q&A

1. Click **Image (PNG/JPG)** and upload `photo.jpg`.  
   - A small local preview is shown in the side panel.
2. Ask:  
   `What's in the image?`
3. Then ask:  
   `Is the person smiling?`

The model uses the same uploaded image as context for subsequent questions in this chat.

### Example 3: Context Reset (New Chat)

1. After uploading a document, ask:  
   `What did I upload earlier?`
2. The bot may say something like:  
   `You uploaded a document discussing XYZ.`
3. Click **New Chat**.
4. Ask again:  
   `What did I upload earlier?`

Now the bot should respond along the lines of:  
`No files have been uploaded yet.`  
because the chat context, document text, and image are all cleared, and a new `chatId` is used.

## 5. Notes & Limitations

- **In-memory only**:
  - State is stored in RAM, keyed by `chatId`.
  - All chats and uploads are lost when the backend process restarts.
- **Supported types**:
  - Documents: `.pdf`, `.txt`
  - Images: `.png`, `.jpg`, `.jpeg`
- **PDF processing**:
  - Text-based PDFs: Text is extracted using `pypdf`.
  - Image-based/scanned PDFs: If text extraction fails or returns minimal text (< 50 chars), PDF pages are converted to images and sent to Gemini, which can read text from images using its vision capabilities.
- **No advanced RAG**:
  - The entire extracted text (or images) is just passed to Gemini as additional context.
  - No embeddings, chunking, or vector search.

This project is meant as a clear, minimal example of integrating Gemini with:
- A Python Flask backend
- A React (Vite + TypeScript) frontend
- File uploads and basic per-chat memory.


