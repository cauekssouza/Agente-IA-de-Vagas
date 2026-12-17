import { Component, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';

interface ChatMessage {
  role: 'user' | 'assistant';
  text: string;
  status?: string;
}

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [FormsModule],
  templateUrl: './app.html',
  styleUrl: './app.css',
})
export class App {
  message = '';
  language = 'auto';
  loading = signal(false);
  error = signal('');
  messages = signal<ChatMessage[]>([]);

  async sendMessage() {
    const content = this.message.trim();
    if (!content || this.loading()) return;

    this.loading.set(true);
    this.error.set('');
    this.message = '';

    this.messages.update((list) => [
      ...list,
      { role: 'user', text: content },
      { role: 'assistant', text: '', status: 'Conectando...' },
    ]);

    const assistantIndex = this.messages().length - 1;

    try {
      const res = await fetch('http://localhost:8080/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: content, language: this.language }),
      });

      if (!res.ok || !res.body) {
        throw new Error(`HTTP ${res.status}`);
      }

      const reader = res.body.getReader();
      const decoder = new TextDecoder('utf-8');
      let buffer = '';

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const blocks = buffer.split('\n\n');
        buffer = blocks.pop() || '';

        for (const block of blocks) {
          const lines = block.split('\n');
          const eventLine = lines.find((l) => l.startsWith('event:'));
          const dataLine = lines.find((l) => l.startsWith('data:'));
          if (!eventLine || !dataLine) continue;

          const event = eventLine.replace('event:', '').trim();
          const data = JSON.parse(dataLine.replace('data:', '').trim());

          if (event === 'tool') {
            this.updateAssistant(
              assistantIndex,
              undefined,
              data.status === 'running' ? `Consultando ${data.name}...` : ''
            );
          } else if (event === 'token') {
            this.updateAssistant(assistantIndex, data.text, '');
          } else if (event === 'error') {
            this.error.set(data.message || 'Erro no agente');
          } else if (event === 'done') {
            this.updateAssistant(assistantIndex, undefined, '');
          }
        }
      }
    } catch (err: any) {
      this.error.set(err?.message || 'Falha ao conectar no gateway Go (:8080)');
      this.updateAssistant(assistantIndex, undefined, '');
    } finally {
      this.loading.set(false);
    }
  }

  private updateAssistant(index: number, appendText?: string, status?: string) {
    this.messages.update((list) =>
      list.map((msg, i) => {
        if (i !== index) return msg;
        return {
          ...msg,
          text: appendText ? msg.text + appendText : msg.text,
          status: status !== undefined ? status : msg.status,
        };
      })
    );
  }

  clearChat() {
    this.messages.set([]);
    this.error.set('');
  }
}