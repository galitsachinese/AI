export interface Message {
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
}

export interface ChatResponse {
  response: string;
  sources: string[];
}

export interface UploadResponse {
  message: string;
  filename: string;
  status: string;
}
