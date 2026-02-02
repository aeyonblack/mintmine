/**
 * useToast - Toast notification composable
 *
 * Provides a global toast notification system with success, error, and info variants.
 */
import { ref } from 'vue'

export interface Toast {
  id: string
  type: 'success' | 'error' | 'info'
  title: string
  message?: string
  duration?: number
}

const toasts = ref<Toast[]>([])
let toastIdCounter = 0

export function useToast() {
  function show(toast: Omit<Toast, 'id'>) {
    const id = `toast-${++toastIdCounter}`
    const duration = toast.duration ?? 5000

    const newToast: Toast = {
      ...toast,
      id,
    }

    toasts.value.push(newToast)

    // Auto-dismiss after duration
    if (duration > 0) {
      setTimeout(() => {
        dismiss(id)
      }, duration)
    }

    return id
  }

  function dismiss(id: string) {
    const index = toasts.value.findIndex((t) => t.id === id)
    if (index > -1) {
      toasts.value.splice(index, 1)
    }
  }

  function success(title: string, message?: string, duration?: number) {
    return show({ type: 'success', title, message, duration })
  }

  function error(title: string, message?: string, duration?: number) {
    return show({ type: 'error', title, message, duration })
  }

  function info(title: string, message?: string, duration?: number) {
    return show({ type: 'info', title, message, duration })
  }

  return {
    toasts,
    show,
    dismiss,
    success,
    error,
    info,
  }
}
