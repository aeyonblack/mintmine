from slack_bolt import App
from .mintmine_command import mintmine_command_callback


def register(app: App):
    app.command("/mintbot")(mintmine_command_callback)
