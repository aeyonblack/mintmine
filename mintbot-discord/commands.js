import 'dotenv/config';

import { ALL_COMMANDS } from './src/command-definitions.js';
import { validateRegisterConfig } from './src/config.js';
import {
  getDiscordApplicationId,
  installGlobalCommands,
  installGuildCommands,
} from './src/discord-client.js';

async function register() {
  validateRegisterConfig();
  const applicationId = getDiscordApplicationId();
  const guildId = process.env.DISCORD_GUILD_ID;
  const scope = (process.env.DISCORD_REGISTER_SCOPE || '').toLowerCase();
  const forceGlobal = scope === 'global';

  if (guildId && !forceGlobal) {
    await installGuildCommands(applicationId, guildId, ALL_COMMANDS);
    console.log(`Registered guild commands for guild ${guildId}`);
    return;
  }

  await installGlobalCommands(applicationId, ALL_COMMANDS);
  console.log('Registered global commands');
}

register().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
