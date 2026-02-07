import 'dotenv/config';
import express from 'express';
import {
  InteractionType,
  InteractionResponseType,
  InteractionResponseFlags,
  verifyKeyMiddleware,
} from 'discord-interactions';

import { handleCommandInteraction } from './src/interaction-handler.js';
import { validateRuntimeConfig } from './src/config.js';
import { sendInteractionFollowup } from './src/discord-client.js';

const app = express();
const PORT = Number(process.env.PORT || 3000);
const INTERACTIONS_PATH = process.env.DISCORD_INTERACTIONS_PATH || '/api/interactions';
const PUBLIC_KEY = process.env.DISCORD_PUBLIC_KEY;
const EPHEMERAL_FLAG = InteractionResponseFlags.EPHEMERAL ?? 64;

validateRuntimeConfig();

app.post(INTERACTIONS_PATH, verifyKeyMiddleware(PUBLIC_KEY), async (req, res) => {
  const { type } = req.body;

  if (type === InteractionType.PING) {
    return res.send({ type: InteractionResponseType.PONG });
  }

  if (type === InteractionType.APPLICATION_COMMAND) {
    const interaction = req.body;
    const sendFollowup = async (content) => {
      const payload = {
        flags: EPHEMERAL_FLAG,
        content: String(content || 'Done.').slice(0, 1900),
      };
      await sendInteractionFollowup(interaction.application_id, interaction.token, payload);
    };

    const response = await handleCommandInteraction(interaction, { sendFollowup });
    return res.send(response);
  }

  return res.status(400).json({ error: 'unsupported interaction type' });
});

app.get('/health', (_req, res) => {
  res.json({ status: 'ok' });
});

app.listen(PORT, () => {
  console.log(`Mintbot Discord listening on port ${PORT}`);
  console.log(`Interactions endpoint: ${INTERACTIONS_PATH}`);
});
