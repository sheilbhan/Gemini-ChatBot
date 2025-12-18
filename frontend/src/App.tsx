import React, { useEffect, useState } from "react";
import { createNewChat, sendChatMessage, uploadDocument, uploadImage } from "./api";
import type { AttachedDoc, AttachedImage, ChatMessage, ChatTab } from "./types";

const App: React.FC = () => {
  const [chatId, setChatId] = useState<string | null>(null);
  const [messagesByChat, setMessagesByChat] = useState<Record<string, ChatMessage[]>>({});
  const messages: ChatMessage[] = chatId ? messagesByChat[chatId] || [] : [];
  const [input, setInput] = useState("");
  const [isSending, setIsSending] = useState(false);
  const [isUploadingDoc, setIsUploadingDoc] = useState(false);
  const [isUploadingImage, setIsUploadingImage] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [attachedFiles, setAttachedFiles] = useState<
    Record<
      string,
      {
        docs: AttachedDoc[];
        images: AttachedImage[];
      }
    >
  >({});
  const [tabs, setTabs] = useState<ChatTab[]>([]);

  useEffect(() => {
    // Initialize a new chat on first load
    (async () => {
      try {
        const id = await createNewChat();
        setChatId(id);
        setMessagesByChat((prev) => ({
          ...prev,
          [id]: []
        }));
        setAttachedFiles((prev) => ({
          ...prev,
          [id]: { docs: [], images: [] }
        }));
        setTabs([{ id, title: "New chat" }]);
      } catch (e) {
        setError((e as Error).message);
      }
    })();
  }, []);

  const handleSend = async () => {
    if (!chatId || !input.trim()) return;
    setIsSending(true);
    setError(null);
    try {
      const optimistic: ChatMessage[] = [...messages, { role: "user", content: input }];
      setMessagesByChat((prev) => ({
        ...prev,
        [chatId]: optimistic
      }));
      const res = await sendChatMessage(chatId, input.trim());
      setMessagesByChat((prev) => ({
        ...prev,
        [chatId]: res.messages
      }));

      // Set chat title from first user message if still default
      setTabs((prev) =>
        prev.map((t) =>
          t.id === chatId && (t.title === "New chat" || t.title.trim() === "")
            ? { ...t, title: input.trim().slice(0, 40) }
            : t
        )
      );
      setInput("");
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setIsSending(false);
    }
  };

  const handleNewChat = async () => {
    setIsSending(true);
    setError(null);
    try {
      const id = await createNewChat();
      setChatId(id);
      setMessagesByChat((prev) => ({
        ...prev,
        [id]: []
      }));
      setAttachedFiles((prev) => ({
        ...prev,
        [id]: { docs: [], images: [] }
      }));
      setTabs((prev) => [...prev, { id, title: "New chat" }]);
      setInput("");
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setIsSending(false);
    }
  };

  const handleDocumentChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    if (!chatId || !e.target.files || e.target.files.length === 0) return;
    const file = e.target.files[0];
    setIsUploadingDoc(true);
    setError(null);
    try {
      const res = await uploadDocument(chatId, file);
      const len = res.docTextLength ?? 0;
      const status = len === 0 ? "Document text seems empty" : "Document attached";
      setAttachedFiles((prev) => {
        const current = prev[chatId] ?? { docs: [], images: [] };
        return {
          ...prev,
          [chatId]: {
            ...current,
            docs: [...current.docs, { name: file.name, status }]
          }
        };
      });
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setIsUploadingDoc(false);
      e.target.value = "";
    }
  };

  const handleImageChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    if (!chatId || !e.target.files || e.target.files.length === 0) return;
    const file = e.target.files[0];
    setIsUploadingImage(true);
    setError(null);
    try {
      await uploadImage(chatId, file);
      const url = URL.createObjectURL(file);
      setAttachedFiles((prev) => {
        const current = prev[chatId] ?? { docs: [], images: [] };
        return {
          ...prev,
          [chatId]: {
            ...current,
            images: [...current.images, { name: file.name, previewUrl: url }]
          }
        };
      });
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setIsUploadingImage(false);
      e.target.value = "";
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      if (!isSending) {
        handleSend();
      }
    }
  };

  const handleSelectTab = (id: string) => {
    if (id === chatId) return;
    setChatId(id);
    setError(null);
  };

  return (
    <div className="app">
      <header className="app-header">
        <h1>Gemini Chatbot</h1>
        <button onClick={handleNewChat} disabled={isSending}>
          New Chat
        </button>
      </header>

      {tabs.length > 0 && (
        <div className="chat-tabs">
          {tabs.map((tab) => (
            <button
              key={tab.id}
              className={`chat-tab ${tab.id === chatId ? "active" : ""}`}
              onClick={() => handleSelectTab(tab.id)}
            >
              {tab.title || "Untitled"}
            </button>
          ))}
        </div>
      )}

      <main className="chat-container">
        <section className="messages">
          {messages.length === 0 && <div className="empty">Start by sending a message or uploading a file.</div>}
          {messages.map((m, idx) => (
            <div key={idx} className={`message ${m.role}`}>
              <div className="role">{m.role === "user" ? "You" : "Bot"}</div>
              <div className="content">{m.content}</div>
            </div>
          ))}
        </section>

        <section className="side-panel">
          <div className="upload-group">
            <label className="upload-label">
              Document (PDF/TXT)
              <input type="file" accept=".pdf,.txt" onChange={handleDocumentChange} disabled={!chatId || isUploadingDoc} />
            </label>
            {isUploadingDoc && <div className="loading">Uploading document...</div>}
          </div>

          <div className="upload-group">
            <label className="upload-label">
              Image (PNG/JPG)
              <input
                type="file"
                accept="image/png,image/jpeg"
                onChange={handleImageChange}
                disabled={!chatId || isUploadingImage}
              />
            </label>
            {isUploadingImage && <div className="loading">Uploading image...</div>}
          </div>

          {chatId &&
            attachedFiles[chatId] &&
            (attachedFiles[chatId].docs.length > 0 || attachedFiles[chatId].images.length > 0) && (
            <div className="attached-files">
              <h3 className="attached-files-title">Attached Files</h3>
              <ul className="attached-files-list">
                {attachedFiles[chatId].docs.map((doc, idx) => (
                  <li key={`doc-${idx}`} className="attached-file-item">
                    <span className="file-icon">📄</span>
                    <div className="file-info">
                      <div className="file-name">{doc.name}</div>
                      <div className={`file-status ${doc.status.includes("empty") ? "warning" : "success"}`}>{doc.status}</div>
                    </div>
                  </li>
                ))}
                {attachedFiles[chatId].images.map((img, idx) => (
                  <li key={`img-${idx}`} className="attached-file-item">
                    <span className="file-icon">🖼️</span>
                    <div className="file-info">
                      <div className="file-name">{img.name}</div>
                      <div className="file-status success">Image attached</div>
                    </div>
                    <div className="image-preview-small">
                      <img src={img.previewUrl} alt="Preview" />
                    </div>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {error && <div className="error">{error}</div>}
          {isSending && <div className="loading">Sending message...</div>}
        </section>
      </main>

      <footer className="input-bar">
        <input
          type="text"
          placeholder="Type your message..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          disabled={!chatId || isSending}
        />
        <button onClick={handleSend} disabled={!chatId || isSending || !input.trim()}>
          {isSending ? "Sending..." : "Send"}
        </button>
      </footer>
    </div>
  );
};

export default App;


