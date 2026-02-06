import logging
from unittest.mock import Mock, patch

from slack_sdk import WebClient

from listeners.actions.alert_actions import (
    handle_alert_pause,
    handle_alert_resume,
    handle_alert_run,
    handle_notif_view,
)

test_logger = logging.getLogger(__name__)

FAKE_ALERT = {
    "id": "abc-123",
    "name": "Test Alert",
    "query": "test query",
    "sources": ["reddit"],
    "frequency": "daily",
    "schedule_time": "09:00",
    "enabled": True,
}


def _make_body(action_id):
    return {
        "user": {"id": "U123"},
        "actions": [{"action_id": action_id}],
        "channel": {"id": "C123"},
    }


class TestHandleAlertPause:
    @patch("listeners.actions.alert_actions.api_client")
    def test_pause(self, mock_api):
        mock_api.update_alert.return_value = {**FAKE_ALERT, "enabled": False}
        ack = Mock()
        client = Mock(WebClient)
        body = _make_body("alert_pause:abc-123")

        handle_alert_pause(ack=ack, body=body, client=client, logger=test_logger)

        ack.assert_called_once()
        mock_api.update_alert.assert_called_once_with("abc-123", {"enabled": False})
        client.chat_postEphemeral.assert_called_once()
        call_kwargs = client.chat_postEphemeral.call_args.kwargs
        assert "Paused" in call_kwargs["text"]
        assert "Test Alert" in call_kwargs["text"]


class TestHandleAlertResume:
    @patch("listeners.actions.alert_actions.api_client")
    def test_resume(self, mock_api):
        mock_api.update_alert.return_value = {**FAKE_ALERT, "enabled": True}
        ack = Mock()
        client = Mock(WebClient)
        body = _make_body("alert_resume:abc-123")

        handle_alert_resume(ack=ack, body=body, client=client, logger=test_logger)

        ack.assert_called_once()
        mock_api.update_alert.assert_called_once_with("abc-123", {"enabled": True})
        call_kwargs = client.chat_postEphemeral.call_args.kwargs
        assert "Resumed" in call_kwargs["text"]


class TestHandleAlertRun:
    @patch("listeners.actions.alert_actions.api_client")
    def test_run(self, mock_api):
        mock_api.run_alert.return_value = {"message": "Alert executed successfully"}
        ack = Mock()
        client = Mock(WebClient)
        body = _make_body("alert_run:abc-123")

        handle_alert_run(ack=ack, body=body, client=client, logger=test_logger)

        ack.assert_called_once()
        mock_api.run_alert.assert_called_once_with("abc-123")
        call_kwargs = client.chat_postEphemeral.call_args.kwargs
        assert "Alert executed successfully" in call_kwargs["text"]

    @patch("listeners.actions.alert_actions.api_client")
    def test_run_failure(self, mock_api):
        mock_api.run_alert.return_value = None
        ack = Mock()
        client = Mock(WebClient)
        body = _make_body("alert_run:abc-123")

        handle_alert_run(ack=ack, body=body, client=client, logger=test_logger)

        ack.assert_called_once()
        call_kwargs = client.chat_postEphemeral.call_args.kwargs
        assert "Failed" in call_kwargs["text"]


class TestHandleNotifView:
    def test_ack_only(self):
        ack = Mock()
        body = {"user": {"id": "U123"}}

        handle_notif_view(ack=ack, body=body, logger=test_logger)

        ack.assert_called_once()
