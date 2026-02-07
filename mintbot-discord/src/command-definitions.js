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
      description: 'Run an alert immediately by id or name',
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
