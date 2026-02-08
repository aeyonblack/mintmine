function toShortId(id) {
  if (!id) return 'unknown';
  return String(id).slice(0, 8);
}

export function formatFrequency(alert) {
  if (alert.is_once_off) {
    return 'Once-off';
  }
  if (alert.frequency === 'realtime') {
    const interval = alert.schedule_interval_minutes || 15;
    return `Every ${interval}m`;
  }
  if (alert.frequency === 'weekly') {
    const day = alert.schedule_day || 'monday';
    return `Weekly ${day.slice(0, 3)} ${alert.schedule_time}`;
  }
  return `Daily ${alert.schedule_time || '09:00'}`;
}

export function formatAlertLine(alert, index) {
  const status = alert.enabled ? 'active' : 'paused';
  const freq = formatFrequency(alert);
  return `${index}) ${alert.name} [${toShortId(alert.id)}] - ${status} - ${freq}`;
}

export function buildAlertsList(alerts, { heading = 'Your alerts', max = 10 } = {}) {
  if (!alerts || alerts.length === 0) {
    return `${heading}\nNo alerts found.`;
  }

  const lines = [heading];
  for (let i = 0; i < Math.min(max, alerts.length); i += 1) {
    lines.push(formatAlertLine(alerts[i], i + 1));
  }

  if (alerts.length > max) {
    lines.push(`...and ${alerts.length - max} more`);
  }

  return lines.join('\n');
}

export function normalizeTarget(target) {
  return (target || '').trim().toLowerCase();
}

export function findAlertByTarget(alerts, target) {
  const normalized = normalizeTarget(target);
  if (!normalized) return { match: null, reason: 'missing_target' };

  const exactId = alerts.find((alert) => String(alert.id).toLowerCase() === normalized);
  if (exactId) return { match: exactId };

  const prefixMatches = alerts.filter((alert) => String(alert.id).toLowerCase().startsWith(normalized));
  if (prefixMatches.length === 1) return { match: prefixMatches[0] };
  if (prefixMatches.length > 1) return { match: null, reason: 'ambiguous' };

  const nameMatches = alerts.filter((alert) => String(alert.name || '').toLowerCase().includes(normalized));
  if (nameMatches.length === 1) return { match: nameMatches[0] };
  if (nameMatches.length > 1) return { match: null, reason: 'ambiguous' };

  return { match: null, reason: 'not_found' };
}
