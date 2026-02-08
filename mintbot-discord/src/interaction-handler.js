import {
  InteractionResponseFlags,
  InteractionResponseType,
} from 'discord-interactions';

import {
  getAlerts,
  getNotificationStatus,
  linkDiscordChannel,
  runOnceAlert,
  unlinkDiscordChannel,
  updateAlert,
} from './mintmine-client.js';
import { findAlertByTarget, buildAlertsList } from './formatters.js';
import { getChannel, getGuild } from './discord-client.js';

const EPHEMERAL_FLAG = InteractionResponseFlags.EPHEMERAL ?? 64;
const RUN_IDEMPOTENCY_TTL_MS = Number(process.env.MINTBOT_RUN_IDEMPOTENCY_TTL_MS || 600000);
const runIdempotencyMap = new Map();
const MAX_TOP_RESULTS = 5;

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

function logRunEvent(event, fields) {
  const payload = { event, ...fields };
  console.info(JSON.stringify(payload));
}

function parseSubcommand(data) {
  const sub = data?.options?.[0] ?? null;
  const subcommand = sub?.name || 'help';
  const options = sub?.options || [];

  const findOption = (name) => options.find((opt) => opt.name === name)?.value;

  const sourceCandidates = [
    findOption('source_primary'),
    findOption('source_secondary'),
    findOption('source_tertiary'),
  ]
    .map((value) => String(value || '').trim().toLowerCase())
    .filter(Boolean);
  const sources = [...new Set(sourceCandidates)];

  return {
    subcommand,
    target: findOption('target') || '',
    action: findOption('action') || 'show',
    keywords: String(findOption('keywords') || '').trim(),
    sources,
    subreddits: String(findOption('subreddits') || '').trim(),
    timeRange: String(findOption('time_range') || 'week'),
    limit: Number(findOption('limit') || 50),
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

function formatRunOnceResponse(result) {
  const lines = [
    result?.message || 'Once-off run completed.',
    `Results found: ${result?.results_found ?? 0}`,
    `Results sent: ${result?.results_sent ?? 0}`,
  ];

  const topResults = Array.isArray(result?.top_results) ? result.top_results : [];
  if (topResults.length > 0) {
    lines.push('');
    lines.push('Top results:');
    topResults.slice(0, MAX_TOP_RESULTS).forEach((item, index) => {
      const source = item?.source || 'unknown';
      const title = item?.title || 'Untitled';
      const url = item?.url || '';
      lines.push(`${index + 1}. [${source}] ${title}`);
      if (url) lines.push(url);
    });
  }

  if (result?.alert_url) {
    lines.push('');
    lines.push(`View details: ${result.alert_url}`);
  }

  return lines.join('\n');
}

function runRequestSignature(runRequest) {
  const normalizeSemicolonList = (value) =>
    String(value || '')
      .split(';')
      .map((item) => item.trim().toLowerCase())
      .filter(Boolean)
      .join(';');

  const keys = [
    normalizeSemicolonList(runRequest.keywords),
    (runRequest.sources || []).join(','),
    normalizeSemicolonList(runRequest.subreddits),
    runRequest.time_range || 'week',
    String(runRequest.limit || 50),
  ];
  return keys.join('|').toLowerCase();
}

async function handleRun({ keywords, sources, subreddits, timeRange, limit }) {
  if (!keywords) {
    return ephemeral(
      'Usage: /mintbot run keywords:<kw1;kw2;kw3> source_primary:<source> (optional: source_secondary, source_tertiary, subreddits, time_range, limit)',
    );
  }

  if (!sources || sources.length === 0) {
    return ephemeral('Select at least one source.');
  }

  const hasReddit = sources.includes('reddit');
  const hasSubreddits = Boolean(String(subreddits || '').trim());
  if (hasReddit && !hasSubreddits) {
    return ephemeral('At least one subreddit is required when Reddit is selected.');
  }

  const payload = {
    keywords,
    sources,
    subreddits: subreddits || null,
    time_range: timeRange || 'week',
    limit: Number(limit || 50),
    trigger_channel: 'discord',
    timezone: 'UTC',
  };

  const result = await runOnceAlert(payload);
  return ephemeral(formatRunOnceResponse(result));
}

function _pruneIdempotencyMap(now) {
  for (const [key, expiresAt] of runIdempotencyMap.entries()) {
    if (expiresAt <= now) {
      runIdempotencyMap.delete(key);
    }
  }
}

function reserveRunIdempotency(interaction, runSignature) {
  const now = Date.now();
  _pruneIdempotencyMap(now);

  const user = getInteractionUser(interaction);
  const key = [
    interaction.guild_id || 'dm',
    interaction.channel_id || 'dm',
    user?.id || 'unknown',
    String(runSignature || '').trim().toLowerCase(),
  ].join(':');

  const expiresAt = runIdempotencyMap.get(key);
  if (expiresAt && expiresAt > now) {
    return false;
  }

  runIdempotencyMap.set(key, now + RUN_IDEMPOTENCY_TTL_MS);
  return true;
}

async function handleRunWithDeferredFollowup(interaction, runInput, sendFollowup) {
  const runSignature = runRequestSignature({
    keywords: runInput.keywords,
    sources: runInput.sources,
    subreddits: runInput.subreddits,
    time_range: runInput.timeRange,
    limit: runInput.limit,
  });

  if (!reserveRunIdempotency(interaction, runSignature)) {
    logRunEvent('run_idempotency_blocked', {
      interaction_id: interaction?.id || null,
      guild_id: interaction?.guild_id || null,
      channel_id: interaction?.channel_id || null,
      run_signature: runSignature,
    });
    return ephemeral('A matching /mintbot run request was just submitted. Wait a few seconds.');
  }

  logRunEvent('run_accepted', {
    interaction_id: interaction?.id || null,
    guild_id: interaction?.guild_id || null,
    channel_id: interaction?.channel_id || null,
    run_signature: runSignature,
    platform: 'discord',
  });

  setImmediate(async () => {
    try {
      const result = await handleRun(runInput);
      const content = result?.data?.content || 'Run completed.';
      await sendFollowup(content);
      logRunEvent('run_followup_sent', {
        interaction_id: interaction?.id || null,
        guild_id: interaction?.guild_id || null,
        channel_id: interaction?.channel_id || null,
        run_signature: runSignature,
        platform: 'discord',
      });
    } catch (error) {
      const message = error instanceof Error ? error.message : String(error);
      await sendFollowup(`Something went wrong: ${message}`);
      logRunEvent('run_followup_failed', {
        interaction_id: interaction?.id || null,
        guild_id: interaction?.guild_id || null,
        channel_id: interaction?.channel_id || null,
        run_signature: runSignature,
        platform: 'discord',
        error: message,
      });
    }
  });

  return ephemeral(
    'Search started. This can take a few minutes on first run while models warm up. I will post results here when complete.',
  );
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

async function handleMintbotCommand(interaction, { sendFollowup } = {}) {
  const {
    subcommand,
    target,
    action,
    keywords,
    sources,
    subreddits,
    timeRange,
    limit,
  } = parseSubcommand(interaction.data);

  switch (subcommand) {
    case 'alerts':
      return handleAlerts();
    case 'pause':
      return handlePauseResume(target, false);
    case 'resume':
      return handlePauseResume(target, true);
    case 'run':
      {
        const runInput = { keywords, sources, subreddits, timeRange, limit };
        if (sendFollowup) {
          return handleRunWithDeferredFollowup(interaction, runInput, sendFollowup);
        }
        return handleRun(runInput);
      }
    case 'settings':
      return handleSettings(interaction, action);
    default:
      return ephemeral(
        'Usage: /mintbot alerts | pause target:<id|name> | resume target:<id|name> | run keywords:<kw1;kw2;kw3> source_primary:<source> | settings action:<show|connect|disconnect>',
      );
  }
}

export async function handleCommandInteraction(interaction, { sendFollowup } = {}) {
  const name = interaction?.data?.name;
  if (name !== 'mintbot') {
    return ephemeral(`Unknown command: ${name}`);
  }

  try {
    return await handleMintbotCommand(interaction, { sendFollowup });
  } catch (error) {
    const message = error instanceof Error ? error.message : String(error);
    return ephemeral(`Something went wrong: ${message}`);
  }
}
