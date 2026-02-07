import 'dotenv/config';
import express from 'express';
import {
  InteractionType,
  InteractionResponseType,
  verifyKeyMiddleware,
} from 'discord-interactions';

import { handleCommandInteraction } from './src/interaction-handler.js';

const app = express();
const PORT = Number(process.env.PORT || 3000);
const INTERACTIONS_PATH = process.env.DISCORD_INTERACTIONS_PATH || '/api/interactions';
const PUBLIC_KEY = process.env.DISCORD_PUBLIC_KEY;

if (!PUBLIC_KEY) {
  throw new Error('DISCORD_PUBLIC_KEY is not set');
}

app.post(INTERACTIONS_PATH, verifyKeyMiddleware(PUBLIC_KEY), async (req, res) => {
  const { type } = req.body;

  if (type === InteractionType.PING) {
    return res.send({ type: InteractionResponseType.PONG });
  }

  if (type === InteractionType.APPLICATION_COMMAND) {
    const response = await handleCommandInteraction(req.body);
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
