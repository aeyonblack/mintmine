import {
  InteractionResponseFlags,
  InteractionResponseType,
} from 'discord-interactions';

import {
  getAlerts,
  getNotificationStatus,
  linkDiscordChannel,
  runAlert,
  unlinkDiscordChannel,
  updateAlert,
} from './mintmine-client.js';
import { findAlertByTarget, buildAlertsList } from './formatters.js';
import { getChannel, getGuild } from './discord-client.js';

const EPHEMERAL_FLAG = InteractionResponseFlags.EPHEMERAL ?? 64;

function clipContent(text) {
  if (!text) return 'Done.';
  if (text.length <= 1900) return text;
  return `${text.slice(0, 1897)}...`;
}

function ephemeral(content) {
  return {
    type: InteractionResponseType.CHANNEL_MESSAGE_WITH_SOURCE,
    data: {
      flags: EPHEMERAL_FLAG,
      content: clipContent(content),
    },
  };
}

function parseSubcommand(data) {
  const sub = data?.options?.[0] ?? null;
  const subcommand = sub?.name || 'help';
  const options = sub?.options || [];

  const findOption = (name) => options.find((opt) => opt.name === name)?.value;

  return {
    subcommand,
    target: findOption('target') || '',
    action: findOption('action') || 'show',
  };
}

function getInteractionUser(interaction) {
  const user = interaction.member?.user || interaction.user;
  if (!user) return null;
  return {
    id: user.id,
    username: user.username,
    globalName: user.global_name || null,
  };
}

function requireGuildContext(interaction) {
  return Boolean(interaction.guild_id && interaction.channel_id);
}

async function resolveGuildAndChannelNames(guildId, channelId) {
  let guildName = null;
  let channelName = null;

  try {
    const guild = await getGuild(guildId);
    guildName = guild?.name || null;
  } catch {
    guildName = null;
  }

  try {
    const channel = await getChannel(channelId);
    channelName = channel?.name || null;
  } catch {
    channelName = null;
  }

  return { guildName, channelName };
}

async function handleAlerts() {
  const alerts = await getAlerts();
  return ephemeral(buildAlertsList(alerts, { heading: 'Your alerts (latest 10)', max: 10 }));
}

async function handlePauseResume(target, shouldEnable) {
  const verb = shouldEnable ? 'resume' : 'pause';
  const desiredStateLabel = shouldEnable ? 'paused' : 'active';

  const alerts = await getAlerts();
  if (!alerts || alerts.length === 0) {
    return ephemeral('No alerts found.');
  }

  if (!target) {
    const candidates = alerts.filter((alert) => (shouldEnable ? !alert.enabled : alert.enabled));
    if (candidates.length === 0) {
      return ephemeral(`No ${desiredStateLabel} alerts found.`);
    }

    const list = buildAlertsList(candidates, {
      heading: `Alerts you can ${verb} (use /mintbot ${verb} target:<id-or-name>):`,
      max: 10,
    });
    return ephemeral(list);
  }

  const { match, reason } = findAlertByTarget(alerts, target);
  if (!match) {
    if (reason === 'ambiguous') {
      return ephemeral(`Multiple alerts matched "${target}". Use a longer id prefix.`);
    }
    return ephemeral(`No alert matched "${target}".`);
  }

  if (match.enabled === shouldEnable) {
    return ephemeral(`Alert "${match.name}" is already ${shouldEnable ? 'active' : 'paused'}.`);
  }

  const updated = await updateAlert(match.id, { enabled: shouldEnable });
  return ephemeral(`${shouldEnable ? 'Resumed' : 'Paused'} "${updated.name}".`);
}

async function handleRun(target) {
  const alerts = await getAlerts();
  if (!alerts || alerts.length === 0) {
    return ephemeral('No alerts found.');
  }

  if (!target) {
    const list = buildAlertsList(alerts, {
      heading: 'Choose an alert to run (use /mintbot run target:<id-or-name>):',
      max: 10,
    });
    return ephemeral(list);
  }

  const { match, reason } = findAlertByTarget(alerts, target);
  if (!match) {
    if (reason === 'ambiguous') {
      return ephemeral(`Multiple alerts matched "${target}". Use a longer id prefix.`);
    }
    return ephemeral(`No alert matched "${target}".`);
  }

  const result = await runAlert(match.id);
  return ephemeral(result?.message || `Queued "${match.name}".`);
}

async function handleSettings(interaction, action) {
  if (action === 'connect') {
    if (!requireGuildContext(interaction)) {
      return ephemeral('Run this inside a server channel: /mintbot settings action:connect');
    }

    const guildId = interaction.guild_id;
    const channelId = interaction.channel_id;
    const user = getInteractionUser(interaction);
    const names = await resolveGuildAndChannelNames(guildId, channelId);

    await linkDiscordChannel({
      guild_id: guildId,
      guild_name: names.guildName,
      channel_id: channelId,
      channel_name: names.channelName,
      discord_user_id: user?.id || null,
      discord_username: user?.globalName || user?.username || null,
    });

    const readableGuild = names.guildName || guildId;
    const readableChannel = names.channelName || channelId;

    return ephemeral(`Discord alerts linked to #${readableChannel} in ${readableGuild}.`);
  }

  if (action === 'disconnect') {
    await unlinkDiscordChannel();
    return ephemeral('Discord alerts unlinked for this Mintmine user.');
  }

  const status = await getNotificationStatus();
  const discord = status?.discord || {};

  if (!discord.connected) {
    const connectUrl = discord.connect_url || 'not configured';
    return ephemeral(
      [
        'Discord status: not connected',
        `Install/connect URL: ${connectUrl}`,
        'Then run: /mintbot settings action:connect in the channel to receive alerts.',
      ].join('\n'),
    );
  }

  const guildName = discord.guild_name || discord.guild_id || 'unknown guild';
  const channelName = discord.channel_name || discord.channel_id || 'unknown channel';

  return ephemeral(
    [
      'Discord status: connected',
      `Guild: ${guildName}`,
      `Channel: #${channelName}`,
      'Use /mintbot settings action:disconnect to unlink.',
    ].join('\n'),
  );
}

async function handleMintbotCommand(interaction) {
  const { subcommand, target, action } = parseSubcommand(interaction.data);

  switch (subcommand) {
    case 'alerts':
      return handleAlerts();
    case 'pause':
      return handlePauseResume(target, false);
    case 'resume':
      return handlePauseResume(target, true);
    case 'run':
      return handleRun(target);
    case 'settings':
      return handleSettings(interaction, action);
    default:
      return ephemeral(
        'Usage: /mintbot alerts | pause target:<id|name> | resume target:<id|name> | run target:<id|name> | settings action:<show|connect|disconnect>',
      );
  }
}

export async function handleCommandInteraction(interaction) {
  const name = interaction?.data?.name;
  if (name !== 'mintbot') {
    return ephemeral(`Unknown command: ${name}`);
  }

  try {
    return await handleMintbotCommand(interaction);
  } catch (error) {
    const message = error instanceof Error ? error.message : String(error);
    return ephemeral(`Something went wrong: ${message}`);
  }
}
