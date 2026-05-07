import { Component, OnInit, OnDestroy, ViewChild, ElementRef } from '@angular/core';
import { CommonModule, DatePipe } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ChatService } from '../../services/chat.service';
import { Message } from '../../models/message.model';
import { SuggestionsComponent } from '../suggestions/suggestions.component';

@Component({
  selector: 'app-chat-window',
  standalone: true,
  imports: [CommonModule, FormsModule, SuggestionsComponent],
  templateUrl: './chat-window.component.html',
  styleUrls: ['./chat-window.component.scss'],
  providers: [DatePipe]
})
export class ChatWindowComponent implements OnInit, OnDestroy {
  messages: Message[] = [];
  userInput: string = '';
  isLoading: boolean = false;
  currentTypingMessage: string = '';
  typingIndex: number = 0;
  typingInterval: any;
  isDragging: boolean = false;
  @ViewChild('fileInput') fileInput!: ElementRef<HTMLInputElement>;
  @ViewChild('messageInput') messageInput!: ElementRef<HTMLTextAreaElement>;

  constructor(private chatService: ChatService) {}

  ngOnInit(): void {
    this.addWelcomeMessage();
  }

  ngOnDestroy(): void {
    if (this.typingInterval) {
      clearInterval(this.typingInterval);
    }
  }

  addWelcomeMessage(): void {
    this.messages = [{
      role: 'assistant',
      content: 'Hello! I am AI delas alas. How can I help you today?',
      timestamp: new Date()
    }];
  }

  sendMessage(): void {
    if (this.userInput.trim() === '' || this.isLoading) {
      return;
    }

    const userMessage: Message = {
      role: 'user',
      content: this.userInput,
      timestamp: new Date()
    };

    this.messages.push(userMessage);
    const query = this.userInput;
    this.userInput = '';
    this.isLoading = true;

    // Add empty assistant message that will be filled with streamed tokens
    const assistantMessage: Message = {
      role: 'assistant',
      content: '',
      timestamp: new Date()
    };
    this.messages.push(assistantMessage);

    this.chatService.streamMessage(query, this.getConversationHistory()).subscribe({
      next: (token: string) => {
        // Append each token to the assistant message in real-time
        this.messages[this.messages.length - 1].content += token;
      },
      error: (error) => {
        this.isLoading = false;
        this.messages[this.messages.length - 1].content = 'Sorry, I encountered an error. Please try again.';
      },
      complete: () => {
        this.isLoading = false;
      }
    });
  }

  displayTypingEffect(text: string): void {
    this.currentTypingMessage = '';
    this.typingIndex = 0;
    
    const assistantMessage: Message = {
      role: 'assistant',
      content: '',
      timestamp: new Date()
    };
    this.messages.push(assistantMessage);

    this.typingInterval = setInterval(() => {
      if (this.typingIndex < text.length) {
        this.currentTypingMessage += text[this.typingIndex];
        this.messages[this.messages.length - 1].content = this.currentTypingMessage;
        this.typingIndex++;
      } else {
        clearInterval(this.typingInterval);
      }
    }, 20);
  }

  getConversationHistory(): any[] {
    return this.messages.slice(0, -1).map(msg => ({
      role: msg.role,
      content: msg.content
    }));
  }

  onKeyPress(event: KeyboardEvent): void {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      this.sendMessage();
    }
  }

  onSuggestionClick(suggestion: string): void {
    this.userInput = suggestion;
    this.sendMessage();
  }

  clearChat(): void {
    this.messages = [];
    this.addWelcomeMessage();
  }

  triggerFileUpload(): void {
    this.fileInput.nativeElement.click();
  }

  onFileSelected(event: Event): void {
    const input = event.target as HTMLInputElement;
    if (input.files && input.files.length > 0) {
      this.uploadFile(input.files[0]);
    }
  }

  onDragOver(event: DragEvent): void {
    event.preventDefault();
    this.isDragging = true;
  }

  onDrop(event: DragEvent): void {
    event.preventDefault();
    this.isDragging = false;
    
    if (event.dataTransfer && event.dataTransfer.files && event.dataTransfer.files.length > 0) {
      this.uploadFile(event.dataTransfer.files[0]);
    }
  }

  uploadFile(file: File): void {
    const formData = new FormData();
    formData.append('file', file);

    this.chatService.uploadDocument(file).subscribe({
      next: (response: any) => {
        const successMessage: Message = {
          role: 'assistant',
          content: `Document "${file.name}" uploaded successfully! You can now ask questions about its content.`,
          timestamp: new Date()
        };
        this.messages.push(successMessage);
      },
      error: (error) => {
        const errorMessage: Message = {
          role: 'assistant',
          content: 'Failed to upload document. Please try again.',
          timestamp: new Date()
        };
        this.messages.push(errorMessage);
      }
    });
  }

  autoResizeTextarea(event: Event): void {
    const textarea = event.target as HTMLTextAreaElement;
    textarea.style.height = 'auto';
    textarea.style.height = textarea.scrollHeight + 'px';
  }
}
