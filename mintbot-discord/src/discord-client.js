import 'dotenv/config';

function getRequiredEnv(name) {
  const value = process.env[name];
  if (!value) {
    throw new Error(`${name} is not set`);
  }
  return value;
}

function getBotToken() {
  return getRequiredEnv('DISCORD_BOT_TOKEN');
}

export async function discordRequest(endpoint, { method = 'GET', body } = {}) {
  const url = `https://discord.com/api/v10/${endpoint}`;
  const response = await fetch(url, {
    method,
    headers: {
      Authorization: `Bot ${getBotToken()}`,
      'Content-Type': 'application/json; charset=UTF-8',
      'User-Agent': 'MintbotDiscord (https://mintmine.dev, 1.0.0)',
    },
    body: body ? JSON.stringify(body) : undefined,
  });

  if (!response.ok) {
    let details = '';
    try {
      details = JSON.stringify(await response.json());
    } catch {
      details = await response.text();
    }
    throw new Error(`Discord API ${response.status}: ${details}`);
  }

  if (response.status === 204) {
    return null;
  }

  return response.json();
}

export async function installGlobalCommands(applicationId, commands) {
  return discordRequest(`applications/${applicationId}/commands`, {
    method: 'PUT',
    body: commands,
  });
}

export async function installGuildCommands(applicationId, guildId, commands) {
  return discordRequest(`applications/${applicationId}/guilds/${guildId}/commands`, {
    method: 'PUT',
    body: commands,
  });
}

export async function getGuild(guildId) {
  if (!guildId) return null;
  return discordRequest(`guilds/${guildId}`);
}

export async function getChannel(channelId) {
  if (!channelId) return null;
  return discordRequest(`channels/${channelId}`);
}

export function getDiscordApplicationId() {
  return getRequiredEnv('DISCORD_APPLICATION_ID');
}

export async function sendInteractionFollowup(applicationId, interactionToken, payload) {
  if (!applicationId || !interactionToken) {
    throw new Error('Missing interaction context for follow-up');
  }

  const response = await fetch(
    `https://discord.com/api/v10/webhooks/${applicationId}/${interactionToken}`,
    {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json; charset=UTF-8',
      },
      body: JSON.stringify(payload),
    },
  );

  if (!response.ok) {
    let details = '';
    try {
      details = JSON.stringify(await response.json());
    } catch {
      details = await response.text();
    }
    throw new Error(`Discord follow-up ${response.status}: ${details}`);
  }
}
