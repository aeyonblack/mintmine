import 'dotenv/config';

function getMissingKeys(keys) {
  return keys.filter((key) => !process.env[key]);
}

function failIfMissing(scope, keys) {
  const missing = getMissingKeys(keys);
  if (missing.length > 0) {
    throw new Error(`[${scope}] missing required env vars: ${missing.join(', ')}`);
  }
}

export function validateRuntimeConfig() {
  failIfMissing('runtime', [
    'DISCORD_PUBLIC_KEY',
    'DISCORD_BOT_TOKEN',
    'MINTMINE_API_URL',
    'MINTBOT_DISCORD_SHARED_SECRET',
  ]);
}

export function validateRegisterConfig() {
  failIfMissing('register', ['DISCORD_APPLICATION_ID', 'DISCORD_BOT_TOKEN']);
}
