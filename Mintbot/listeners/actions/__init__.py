import re

from slack_bolt import App
from .alert_actions import (
    handle_alert_pause,
    handle_alert_resume,
    handle_alert_run,
    handle_notif_view,
)
from .menu_actions import (
    handle_menu_alerts,
    handle_menu_pause,
    handle_menu_resume,
    handle_menu_run,
    handle_menu_settings,
)


def register(app: App):
    app.action(re.compile(r"^alert_pause:.+$"))(handle_alert_pause)
    app.action(re.compile(r"^alert_resume:.+$"))(handle_alert_resume)
    app.action(re.compile(r"^alert_run:.+$"))(handle_alert_run)
    app.action(re.compile(r"^notif_view:.+$"))(handle_notif_view)
    app.action(re.compile(r"^alert_view:.+$"))(handle_notif_view)
    app.action("menu_alerts")(handle_menu_alerts)
    app.action("menu_pause")(handle_menu_pause)
    app.action("menu_resume")(handle_menu_resume)
    app.action("menu_run")(handle_menu_run)
    app.action("menu_settings")(handle_menu_settings)
