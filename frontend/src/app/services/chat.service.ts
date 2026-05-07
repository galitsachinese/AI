import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Observable } from 'rxjs';

@Injectable({
  providedIn: 'root'
})
export class ChatService {
  private apiUrl = 'http://localhost:8000';

  constructor(private http: HttpClient) {}

  sendMessage(query: string, conversationHistory: any[] = []): Observable<any> {
    const payload = {
      query: query,
      conversation_history: conversationHistory
    };

    return this.http.post(`${this.apiUrl}/chat`, payload);
  }

  streamMessage(query: string, conversationHistory: any[] = []): Observable<string> {
    const payload = {
      query: query,
      conversation_history: conversationHistory
    };

    return new Observable<string>(observer => {
      fetch(`${this.apiUrl}/chat/stream`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      }).then(response => {
        if (!response.ok) {
          observer.error('Failed to stream');
          return;
        }
        const reader = response.body!.getReader();
        const decoder = new TextDecoder();

        function read() {
          reader.read().then(({ done, value }) => {
            if (done) {
              observer.complete();
              return;
            }
            const text = decoder.decode(value, { stream: true });
            const lines = text.split('\n');
            for (const line of lines) {
              if (line.startsWith('data: ')) {
                const data = line.substring(6);
                if (data === '[DONE]') {
                  observer.complete();
                  return;
                }
                observer.next(data);
              }
            }
            read();
          }).catch(err => observer.error(err));
        }
        read();
      }).catch(err => observer.error(err));
    });
  }

  uploadDocument(file: File): Observable<any> {
    const formData = new FormData();
    formData.append('file', file);

    return this.http.post(`${this.apiUrl}/upload`, formData);
  }

  clearVectorstore(): Observable<any> {
    return this.http.delete(`${this.apiUrl}/clear`);
  }
}
