export type Role = "user" | "assistant";

export interface ChatMessage {
  role: Role;
  content: string;
}

export interface ChatSendResponse {
  chatId: string;
  messages: ChatMessage[];
}

export interface ChatTab {
  id: string;
  title: string;
}

export interface AttachedDoc {
  name: string;
  status: string;
}

export interface AttachedImage {
  name: string;
  previewUrl: string;
}



