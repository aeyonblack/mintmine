export const MINTBOT_COMMAND = {
  name: 'mintbot',
  description: 'Manage Mintmine alerts',
  type: 1,
  options: [
    {
      type: 1,
      name: 'alerts',
      description: 'List your alerts',
    },
    {
      type: 1,
      name: 'pause',
      description: 'Pause an alert by id or name',
      options: [
        {
          type: 3,
          name: 'target',
          description: 'Alert id prefix or alert name',
          required: false,
        },
      ],
    },
    {
      type: 1,
      name: 'resume',
      description: 'Resume an alert by id or name',
      options: [
        {
          type: 3,
          name: 'target',
          description: 'Alert id prefix or alert name',
          required: false,
        },
      ],
    },
    {
      type: 1,
      name: 'run',
      description: 'Run a once-off keyword search now',
      options: [
        {
          type: 3,
          name: 'keywords',
          description: 'Keywords separated by ; (only first 3 are used)',
          required: true,
        },
        {
          type: 3,
          name: 'source_primary',
          description: 'Primary source',
          required: true,
          choices: [
            { name: 'Reddit', value: 'reddit' },
            { name: 'Hacker News', value: 'hackernews' },
            { name: 'Product Hunt', value: 'producthunt' },
          ],
        },
        {
          type: 3,
          name: 'source_secondary',
          description: 'Optional second source',
          required: false,
          choices: [
            { name: 'Reddit', value: 'reddit' },
            { name: 'Hacker News', value: 'hackernews' },
            { name: 'Product Hunt', value: 'producthunt' },
          ],
        },
        {
          type: 3,
          name: 'source_tertiary',
          description: 'Optional third source',
          required: false,
          choices: [
            { name: 'Reddit', value: 'reddit' },
            { name: 'Hacker News', value: 'hackernews' },
            { name: 'Product Hunt', value: 'producthunt' },
          ],
        },
        {
          type: 3,
          name: 'subreddits',
          description: 'Subreddits separated by ; (required if Reddit selected)',
          required: false,
        },
        {
          type: 3,
          name: 'time_range',
          description: 'Search time range',
          required: false,
          choices: [
            { name: 'Past day', value: 'day' },
            { name: 'Past week', value: 'week' },
            { name: 'Past month', value: 'month' },
            { name: 'Past 3 months', value: '3months' },
            { name: 'Past 6 months', value: '6months' },
            { name: 'Past year', value: 'year' },
            { name: 'All time', value: 'all' },
          ],
        },
        {
          type: 4,
          name: 'limit',
          description: 'Result limit per source',
          required: false,
          choices: [
            { name: 'Quick (50)', value: 50 },
            { name: 'Standard (100)', value: 100 },
            { name: 'Extended (200)', value: 200 },
          ],
        },
      ],
    },
    {
      type: 1,
      name: 'settings',
      description: 'Show or update Discord settings',
      options: [
        {
          type: 3,
          name: 'action',
          description: 'Choose a settings action',
          required: false,
          choices: [
            { name: 'show', value: 'show' },
            { name: 'connect', value: 'connect' },
            { name: 'disconnect', value: 'disconnect' },
          ],
        },
      ],
    },
  ],
  integration_types: [0, 1],
  contexts: [0, 1, 2],
};

export const ALL_COMMANDS = [MINTBOT_COMMAND];
