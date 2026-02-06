from logging import Logger

from slack_sdk import WebClient

from listeners.blocks import home_view_blocks
from listeners import api_client


def app_home_opened_callback(client: WebClient, event: dict, logger: Logger):
    if event["tab"] != "home":
        return
    try:
        alerts = api_client.get_alerts() or []
        view = home_view_blocks(alerts)
        client.views_publish(user_id=event["user"], view=view)
    except Exception as e:
        logger.error(f"Error publishing home tab: {e}")
