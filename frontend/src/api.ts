import type { ChatSendResponse } from "./types";

const BASE_URL = "http://localhost:5000";

export async function createNewChat(): Promise<string> {
  const res = await fetch(`${BASE_URL}/api/chat/new`, {
    method: "POST"
  });
  if (!res.ok) {
    throw new Error("Failed to create new chat");
  }
  const data = (await res.json()) as { chatId: string };
  return data.chatId;
}

export interface UploadDocumentResponse {
  chatId: string;
  ok: boolean;
  docTextPreview?: string;
  docTextLength?: number;
}

export async function sendChatMessage(chatId: string, message: string): Promise<ChatSendResponse> {
  const res = await fetch(`${BASE_URL}/api/chat/send`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ chatId, message })
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.error || "Failed to send message");
  }
  return (await res.json()) as ChatSendResponse;
}

export async function uploadDocument(chatId: string, file: File): Promise<UploadDocumentResponse> {
  const formData = new FormData();
  formData.append("chatId", chatId);
  formData.append("file", file);

  const res = await fetch(`${BASE_URL}/api/upload/document`, {
    method: "POST",
    body: formData
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.error || "Failed to upload document");
  }
  return (await res.json()) as UploadDocumentResponse;
}

export async function uploadImage(chatId: string, file: File): Promise<void> {
  const formData = new FormData();
  formData.append("chatId", chatId);
  formData.append("file", file);

  const res = await fetch(`${BASE_URL}/api/upload/image`, {
    method: "POST",
    body: formData
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.error || "Failed to upload image");
  }
}


