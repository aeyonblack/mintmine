/**
 * API Client
 *
 * Centralized HTTP client with auth recovery, timeout handling,
 * bounded retries, and SSE streaming support.
 */
import { API_BASE_URL, DEFAULT_TIMEOUT_MS, STREAM_TIMEOUT_MS } from './config'
import type { ApiError, SearchEvent, RequestOptions } from '@/types/api'
import { createApiError } from '@/types/api'
import { supabase } from '@/services/supabase'
import { getSessionSnapshot, setSessionSnapshot } from '@/services/auth/session'
import { dispatchBillingInterrupt, isBillingErrorCode } from '@/utils/billingAccess'

const AUTH_REFRESH_GRACE_MS = 60_000
const DEFAULT_GET_RETRIES = 2
const DEFAULT_STREAM_RETRIES = 1
const RETRYABLE_STATUS_CODES = new Set([408, 425, 429, 500, 502, 503, 504])

let refreshSessionPromise: Promise<string | null> | null = null

interface RequestExecutionContext {
  signal: AbortSignal
  cleanup: () => void
  didTimeout: () => boolean
}

interface CoreRequestOptions extends RequestOptions {
  body?: string
  retries?: number
}

// =============================================================================
// Core Request Methods
// =============================================================================

export async function get<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const response = await request('GET', path, {
    ...options,
    retries: options.retries ?? DEFAULT_GET_RETRIES,
  })
  return parseJsonResponse<T>(response)
}

export async function post<T>(path: string, body: unknown, options: RequestOptions = {}): Promise<T> {
  const response = await request('POST', path, {
    ...options,
    body: JSON.stringify(body),
    retries: options.retries ?? 0,
  })
  return parseJsonResponse<T>(response)
}

export async function put<T>(path: string, body: unknown, options: RequestOptions = {}): Promise<T> {
  const response = await request('PUT', path, {
    ...options,
    body: JSON.stringify(body),
    retries: options.retries ?? 0,
  })
  return parseJsonResponse<T>(response)
}

export async function del(path: string, options: RequestOptions = {}): Promise<void> {
  await request('DELETE', path, {
    ...options,
    retries: options.retries ?? 0,
  })
}

export async function patch<T>(
  path: string,
  body: unknown,
  options: RequestOptions = {},
): Promise<T> {
  const response = await request('PATCH', path, {
    ...options,
    body: JSON.stringify(body),
    retries: options.retries ?? 0,
  })
  return parseJsonResponse<T>(response)
}

// =============================================================================
// Streaming Support
// =============================================================================

export interface StreamCallbacks {
  onEvent: (event: SearchEvent) => void
  onError?: (error: ApiError) => void
  onComplete?: () => void
}

export async function streamPost(
  path: string,
  body: unknown,
  callbacks: StreamCallbacks,
  options: RequestOptions = {},
): Promise<void> {
  const serializedBody = JSON.stringify(body)
  const retries = options.retries ?? DEFAULT_STREAM_RETRIES

  for (let attempt = 0; attempt <= retries; attempt += 1) {
    const ctx = createRequestExecutionContext(options.signal, options.timeout ?? STREAM_TIMEOUT_MS)
    try {
      const requestHeaders = await buildHeaders(options.headers)
      let response = await fetch(`${API_BASE_URL}${path}`, {
        method: 'POST',
        headers: requestHeaders,
        body: serializedBody,
        signal: ctx.signal,
      })

      if (response.status === 401) {
        const refreshed = await refreshAccessToken()
        if (refreshed) {
          const retryHeaders = await buildHeaders(options.headers)
          response = await fetch(`${API_BASE_URL}${path}`, {
            method: 'POST',
            headers: retryHeaders,
            body: serializedBody,
            signal: ctx.signal,
          })
        }
      }

      if (!response.ok) {
        const apiError = await parseErrorResponse(response)
        if (attempt < retries && isRetryableApiError(apiError)) {
          await wait(getRetryDelay(attempt), options.signal)
          continue
        }
        throw apiError
      }

      if (!response.body) {
        throw createApiError('STREAM_ERROR', 'Response body is null')
      }

      const reader = response.body.getReader()
      const decoder = new TextDecoder()
      let buffer = ''

      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        buffer += decoder.decode(value, { stream: true })
        const lines = buffer.split('\n\n')
        buffer = lines.pop() || ''

        for (const line of lines) {
          if (!line.startsWith('data: ')) continue
          try {
            const event = JSON.parse(line.slice(6)) as SearchEvent
            callbacks.onEvent(event)
          } catch {
            // Skip malformed events without breaking the stream.
          }
        }
      }

      callbacks.onComplete?.()
      return
    } catch (error) {
      const apiError = normalizeError(error, ctx.didTimeout())
      if (attempt < retries && isRetryableApiError(apiError) && !isExternalAbort(apiError)) {
        await wait(getRetryDelay(attempt), options.signal)
        continue
      }
      callbacks.onError?.(apiError)
      throw apiError
    } finally {
      ctx.cleanup()
    }
  }
}

// =============================================================================
// Shared request logic
// =============================================================================

async function request(method: string, path: string, options: CoreRequestOptions): Promise<Response> {
  const retries = options.retries ?? 0

  for (let attempt = 0; attempt <= retries; attempt += 1) {
    const ctx = createRequestExecutionContext(options.signal, options.timeout ?? DEFAULT_TIMEOUT_MS)

    try {
      const requestHeaders = await buildHeaders(options.headers)
      let response = await fetch(`${API_BASE_URL}${path}`, {
        method,
        headers: requestHeaders,
        body: options.body,
        signal: ctx.signal,
      })

      if (response.status === 401) {
        const refreshed = await refreshAccessToken()
        if (refreshed) {
          const retryHeaders = await buildHeaders(options.headers)
          response = await fetch(`${API_BASE_URL}${path}`, {
            method,
            headers: retryHeaders,
            body: options.body,
            signal: ctx.signal,
          })
        }
      }

      if (response.ok) {
        return response
      }

      const apiError = await parseErrorResponse(response)
      if (attempt < retries && isRetryableApiError(apiError)) {
        await wait(getRetryDelay(attempt), options.signal)
        continue
      }

      throw apiError
    } catch (error) {
      const apiError = normalizeError(error, ctx.didTimeout())
      if (attempt < retries && isRetryableApiError(apiError) && !isExternalAbort(apiError)) {
        await wait(getRetryDelay(attempt), options.signal)
        continue
      }
      throw apiError
    } finally {
      ctx.cleanup()
    }
  }

  throw createApiError('UNKNOWN_ERROR', 'Request failed unexpectedly')
}

async function buildHeaders(headers: Record<string, string> = {}): Promise<Record<string, string>> {
  const output: Record<string, string> = {
    'Content-Type': 'application/json',
    ...headers,
  }

  const accessToken = await getAccessToken()
  if (accessToken) {
    output.Authorization = `Bearer ${accessToken}`
  }

  return output
}

async function getAccessToken(): Promise<string | null> {
  const cachedSession = getSessionSnapshot()
  if (
    cachedSession.accessToken &&
    (!cachedSession.expiresAtMs || cachedSession.expiresAtMs - Date.now() > AUTH_REFRESH_GRACE_MS)
  ) {
    return cachedSession.accessToken
  }

  const { data } = await supabase.auth.getSession()
  setSessionSnapshot(data.session)
  return data.session?.access_token ?? null
}

async function refreshAccessToken(): Promise<string | null> {
  if (!refreshSessionPromise) {
    refreshSessionPromise = (async () => {
      const { data, error } = await supabase.auth.refreshSession()
      if (error || !data.session) {
        setSessionSnapshot(null)
        return null
      }
      setSessionSnapshot(data.session)
      return data.session?.access_token ?? null
    })().finally(() => {
      refreshSessionPromise = null
    })
  }

  return refreshSessionPromise
}

function createRequestExecutionContext(
  externalSignal?: AbortSignal,
  timeoutMs = DEFAULT_TIMEOUT_MS,
): RequestExecutionContext {
  const controller = new AbortController()
  let didTimeout = false

  const timeoutId = window.setTimeout(() => {
    didTimeout = true
    controller.abort()
  }, timeoutMs)

  const cleanupFns: Array<() => void> = []

  if (externalSignal) {
    if (externalSignal.aborted) {
      controller.abort()
    } else {
      const forwardAbort = () => controller.abort()
      externalSignal.addEventListener('abort', forwardAbort, { once: true })
      cleanupFns.push(() => externalSignal.removeEventListener('abort', forwardAbort))
    }
  }

  return {
    signal: controller.signal,
    cleanup: () => {
      window.clearTimeout(timeoutId)
      cleanupFns.forEach((fn) => fn())
    },
    didTimeout: () => didTimeout,
  }
}

function getRetryDelay(attempt: number): number {
  return Math.min(400 * 2 ** attempt, 2_500)
}

function wait(ms: number, signal?: AbortSignal): Promise<void> {
  return new Promise((resolve, reject) => {
    let timeoutId = 0

    const cleanup = () => {
      window.clearTimeout(timeoutId)
      signal?.removeEventListener('abort', handleAbort)
    }

    const handleAbort = () => {
      cleanup()
      reject(createApiError('ABORTED', 'Request was cancelled'))
    }

    timeoutId = window.setTimeout(() => {
      cleanup()
      resolve()
    }, ms)

    if (signal?.aborted) {
      handleAbort()
      return
    }

    signal?.addEventListener('abort', handleAbort, { once: true })
  })
}

function isRetryableApiError(error: ApiError): boolean {
  if (error.code === 'NETWORK_ERROR' || error.code === 'TIMEOUT') return true
  const httpStatus = getHttpStatusFromCode(error.code)
  return httpStatus !== null && RETRYABLE_STATUS_CODES.has(httpStatus)
}

function isExternalAbort(error: ApiError): boolean {
  return error.code === 'ABORTED'
}

function getHttpStatusFromCode(code: string): number | null {
  if (!code.startsWith('HTTP_')) return null
  const parsed = Number(code.slice(5))
  return Number.isFinite(parsed) ? parsed : null
}

async function parseJsonResponse<T>(response: Response): Promise<T> {
  try {
    return (await response.json()) as T
  } catch {
    throw createApiError('INVALID_JSON', 'Response payload was not valid JSON')
  }
}

// =============================================================================
// Error Handling
// =============================================================================

async function parseErrorResponse(response: Response): Promise<ApiError> {
  try {
    const body = await response.json()
    const details =
      body && typeof body === 'object' && body.details && typeof body.details === 'object'
        ? (body.details as Record<string, unknown>)
        : (body as Record<string, unknown>)

    const error = createApiError(
      body.code || `HTTP_${response.status}`,
      body.message || body.detail || response.statusText,
      details,
    )

    const requestPath = (() => {
      try {
        const url = new URL(response.url)
        return url.pathname
      } catch {
        return undefined
      }
    })()

    if (isBillingErrorCode(error.code)) {
      dispatchBillingInterrupt({
        code: error.code,
        message: error.message,
        details: error.details,
        requestPath,
        status: response.status,
      })
    }

    return error
  } catch {
    return createApiError(`HTTP_${response.status}`, response.statusText || 'Request failed')
  }
}

function normalizeError(error: unknown, didTimeout = false): ApiError {
  if (didTimeout) {
    return createApiError('TIMEOUT', 'Request timed out')
  }

  if (error instanceof DOMException && error.name === 'AbortError') {
    return createApiError('ABORTED', 'Request was cancelled')
  }

  if (error instanceof TypeError) {
    return createApiError('NETWORK_ERROR', 'Network error - please check your connection')
  }

  if (typeof error === 'object' && error !== null && 'code' in error) {
    return error as ApiError
  }

  return createApiError('UNKNOWN_ERROR', String(error))
}
