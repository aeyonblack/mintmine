/**
 * Toast Composable
 *
 * Simple, reactive toast notification system.
 * Provides a singleton toast state that can be accessed from any component.
 */
import { ref, readonly } from 'vue'

// =============================================================================
// Types
// =============================================================================

export type ToastType = 'success' | 'error' | 'warning' | 'info'

export interface Toast {
    id: string
    type: ToastType
    message: string
    duration: number
}

// =============================================================================
// Singleton State
// =============================================================================

const toasts = ref<Toast[]>([])
let toastId = 0

// =============================================================================
// Actions
// =============================================================================

function addToast(type: ToastType, message: string, duration = 4000): string {
    const id = `toast-${++toastId}`

    toasts.value.push({ id, type, message, duration })

    // Auto-remove after duration
    if (duration > 0) {
        setTimeout(() => removeToast(id), duration)
    }

    return id
}

function removeToast(id: string): void {
    const index = toasts.value.findIndex(t => t.id === id)
    if (index !== -1) {
        toasts.value.splice(index, 1)
    }
}

function clearAll(): void {
    toasts.value = []
}

// =============================================================================
// Composable
// =============================================================================

export function useToast() {
    return {
        // State (readonly to prevent external mutations)
        toasts: readonly(toasts),

        // Actions
        success: (message: string, duration?: number) => addToast('success', message, duration),
        error: (message: string, duration?: number) => addToast('error', message, duration ?? 6000),
        warning: (message: string, duration?: number) => addToast('warning', message, duration),
        info: (message: string, duration?: number) => addToast('info', message, duration),
        remove: removeToast,
        clearAll,
    }
}
