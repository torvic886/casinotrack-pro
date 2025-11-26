import { Injectable, signal } from '@angular/core';

@Injectable({ providedIn: 'root' })
export class ToastService {

  toasts = signal<{ id: number; type: 'success' | 'error'; message: string }[]>([]);

  showSuccess(message: string) {
    this.addToast('success', message);
  }

  showError(message: string) {
    this.addToast('error', message);
  }

  private addToast(type: 'success' | 'error', message: string) {
    const id = Date.now();

    this.toasts.update(t => [...t, { id, type, message }]);

    setTimeout(() => {
      this.toasts.update(t => t.filter(x => x.id !== id));
    }, 3000);
  }
}
