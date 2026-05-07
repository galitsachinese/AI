import { Component, Output, EventEmitter } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ChatService } from '../../services/chat.service';

@Component({
  selector: 'app-upload-bar',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './upload-bar.component.html',
  styleUrls: ['./upload-bar.component.scss']
})
export class UploadBarComponent {
  @Output() uploadComplete = new EventEmitter<any>();
  
  isDragging: boolean = false;
  isUploading: boolean = false;
  uploadProgress: number = 0;
  selectedFile: File | null = null;

  constructor(private chatService: ChatService) {}

  onDragOver(event: DragEvent): void {
    event.preventDefault();
    event.stopPropagation();
    this.isDragging = true;
  }

  onDragLeave(event: DragEvent): void {
    event.preventDefault();
    event.stopPropagation();
    this.isDragging = false;
  }

  onDrop(event: DragEvent): void {
    event.preventDefault();
    event.stopPropagation();
    this.isDragging = false;

    const files = event.dataTransfer?.files;
    if (files && files.length > 0) {
      this.handleFile(files[0]);
    }
  }

  onFileSelected(event: Event): void {
    const input = event.target as HTMLInputElement;
    if (input.files && input.files.length > 0) {
      this.handleFile(input.files[0]);
    }
  }

  handleFile(file: File): void {
    const validTypes = ['application/pdf', 'text/plain'];
    
    if (!validTypes.includes(file.type)) {
      alert('Please upload only PDF or TXT files');
      return;
    }

    this.selectedFile = file;
    this.uploadFile(file);
  }

  uploadFile(file: File): void {
    this.isUploading = true;
    this.uploadProgress = 0;

    // Simulate progress
    const progressInterval = setInterval(() => {
      if (this.uploadProgress < 90) {
        this.uploadProgress += 10;
      }
    }, 200);

    this.chatService.uploadDocument(file).subscribe({
      next: (response) => {
        clearInterval(progressInterval);
        this.uploadProgress = 100;
        
        setTimeout(() => {
          this.isUploading = false;
          this.uploadProgress = 0;
          this.selectedFile = null;
          this.uploadComplete.emit({
            message: response.message,
            filename: response.filename
          });
        }, 500);
      },
      error: (error) => {
        clearInterval(progressInterval);
        this.isUploading = false;
        this.uploadProgress = 0;
        this.selectedFile = null;
        alert('Error uploading file: ' + error.message);
      }
    });
  }

  cancelUpload(): void {
    this.isUploading = false;
    this.uploadProgress = 0;
    this.selectedFile = null;
  }
}
