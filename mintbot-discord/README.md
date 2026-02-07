# Mintbot Discord

Discord slash-command integration for Mintmine.

## Features

- `/mintbot alerts`
- `/mintbot pause target:<id|name>`
- `/mintbot resume target:<id|name>`
- `/mintbot run target:<id|name>`
- `/mintbot settings action:<show|connect|disconnect>`

All command responses are ephemeral.

## Setup

1. Copy env template and fill values:

```bash
cp .env.sample .env
```

2. Install deps:

```bash
npm install
```

3. Register commands:

```bash
npm run register
```

- If `DISCORD_GUILD_ID` is set, commands are registered to that guild (fast for development).
- If `DISCORD_GUILD_ID` is missing, commands are registered globally.
- You can force global registration with:

```bash
npm run register:global
```

4. Run service:

```bash
npm run start
```

## Required env vars

- `DISCORD_APPLICATION_ID`
- `DISCORD_PUBLIC_KEY`
- `DISCORD_BOT_TOKEN`
- `MINTMINE_API_URL`
- `MINTBOT_DISCORD_SHARED_SECRET`

## Endpoint

- Interactions path defaults to `/api/interactions` and can be overridden with `DISCORD_INTERACTIONS_PATH`.
