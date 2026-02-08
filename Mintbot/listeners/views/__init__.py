from slack_bolt import App
from listeners.commands.mintmine_command import handle_run_once_view_submission
from listeners.run_once import RUN_MODAL_CALLBACK_ID


def register(app: App):
    app.view(RUN_MODAL_CALLBACK_ID)(handle_run_once_view_submission)
