import 'dotenv/config';

const BASE_URL = process.env.MINTMINE_API_URL || 'http://localhost:8000';
const SHARED_SECRET = process.env.MINTBOT_DISCORD_SHARED_SECRET;
const HTTP_TIMEOUT_MS = Number(process.env.MINTMINE_HTTP_TIMEOUT_MS || 10000);
const HTTP_MAX_RETRIES = Number(process.env.MINTMINE_HTTP_MAX_RETRIES || 2);
const HTTP_RETRY_BACKOFF_MS = Number(process.env.MINTMINE_HTTP_RETRY_BACKOFF_MS || 250);

function buildUrl(path) {
  return `${BASE_URL}${path}`;
}

function shouldRetryStatus(status) {
  return status === 429 || status >= 500;
}

function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

async function request(path, { method = 'GET', body, internal = false } = {}) {
  const headers = {
    'Content-Type': 'application/json',
  };

  if (internal) {
    if (!SHARED_SECRET) {
      throw new Error('MINTBOT_DISCORD_SHARED_SECRET is not set');
    }
    headers['X-Mintbot-Secret'] = SHARED_SECRET;
  }

  let lastError;

  for (let attempt = 1; attempt <= HTTP_MAX_RETRIES + 1; attempt += 1) {
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), HTTP_TIMEOUT_MS);

    try {
      const response = await fetch(buildUrl(path), {
        method,
        headers,
        body: body ? JSON.stringify(body) : undefined,
        signal: controller.signal,
      });

      if (!response.ok && shouldRetryStatus(response.status) && attempt <= HTTP_MAX_RETRIES) {
        await sleep(HTTP_RETRY_BACKOFF_MS * 2 ** (attempt - 1));
        continue;
      }

      const contentType = response.headers.get('content-type') || '';
      const isJson = contentType.includes('application/json');
      const payload = isJson ? await response.json() : await response.text();

      if (!response.ok) {
        const message =
          typeof payload === 'string' ? payload : payload?.detail || JSON.stringify(payload);
        throw new Error(`Mintmine API ${response.status}: ${message}`);
      }

      return payload;
    } catch (error) {
      lastError = error;
      const isAbort = error?.name === 'AbortError';
      const isNetwork = error instanceof TypeError;
      if (!isAbort && !isNetwork) {
        break;
      }
      if (attempt > HTTP_MAX_RETRIES) {
        break;
      }
      await sleep(HTTP_RETRY_BACKOFF_MS * 2 ** (attempt - 1));
    } finally {
      clearTimeout(timeout);
    }
  }

  throw lastError instanceof Error ? lastError : new Error(String(lastError));
}

export function getAlerts() {
  return request('/api/alerts');
}

export function updateAlert(alertId, updates) {
  return request(`/api/alerts/${alertId}`, {
    method: 'PUT',
    body: updates,
  });
}

export function runAlert(alertId) {
  return request(`/api/alerts/${alertId}/test`, {
    method: 'POST',
    body: {},
  });
}

export function getNotificationStatus() {
  return request('/api/notifications/status');
}

export function linkDiscordChannel(payload) {
  return request('/api/discord/link', {
    method: 'POST',
    body: payload,
    internal: true,
  });
}

export function unlinkDiscordChannel() {
  return request('/api/discord/unlink', {
    method: 'POST',
    internal: true,
  });
}
