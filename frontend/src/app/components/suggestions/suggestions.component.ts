import { Component, Output, EventEmitter } from '@angular/core';
import { CommonModule } from '@angular/common';

@Component({
  selector: 'app-suggestions',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './suggestions.component.html',
  styleUrls: ['./suggestions.component.scss']
})
export class SuggestionsComponent {
  @Output() suggestionClicked = new EventEmitter<string>();

  suggestions = [
    'What is De La Salas?',
    'Tell me about the programs offered',
    'How do I apply for admission?',
    'What are the tuition fees?',
    'Contact information',
    'Campus facilities'
  ];

  onSuggestionClick(suggestion: string): void {
    this.suggestionClicked.emit(suggestion);
  }
}
