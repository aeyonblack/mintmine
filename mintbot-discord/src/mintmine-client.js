import 'dotenv/config';

const BASE_URL = process.env.MINTMINE_API_URL || 'http://localhost:8000';
const SHARED_SECRET = process.env.MINTBOT_DISCORD_SHARED_SECRET;

function buildUrl(path) {
  return `${BASE_URL}${path}`;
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

  const response = await fetch(buildUrl(path), {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });

  const contentType = response.headers.get('content-type') || '';
  const isJson = contentType.includes('application/json');
  const payload = isJson ? await response.json() : await response.text();

  if (!response.ok) {
    const message = typeof payload === 'string' ? payload : payload?.detail || JSON.stringify(payload);
    throw new Error(`Mintmine API ${response.status}: ${message}`);
  }

  return payload;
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
