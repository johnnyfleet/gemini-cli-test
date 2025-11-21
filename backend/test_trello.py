import pytest
from unittest.mock import patch
import requests # Added import
from backend.trello import get_board_data

@pytest.fixture
def mock_env_vars(monkeypatch):
    monkeypatch.setenv("TRELLO_API_KEY", "test_key")
    monkeypatch.setenv("TRELLO_API_TOKEN", "test_token")

@pytest.fixture
def mock_requests_get(mocker):
    return mocker.patch("requests.get")

def test_get_board_data_success(mock_env_vars, mock_requests_get):
    mock_requests_get.return_value.status_code = 200
    mock_requests_get.return_value.json.return_value = {"id": "board123", "name": "Test Board"}

    board_id = "board123"
    data = get_board_data(board_id)

    assert data == {"id": "board123", "name": "Test Board"}
    mock_requests_get.assert_called_once_with(
        f"https://api.trello.com/1/boards/{board_id}",
        params={
            "key": "test_key",
            "token": "test_token",
            "lists": "all",
            "cards": "all",
            "actions": "all",
            "action_fields": "date,data",
            "card_fields": "idList,name,dateLastActivity,closed",
            "list_fields": "name,pos",
        },
    )

def test_get_board_data_missing_env_vars(monkeypatch):
    monkeypatch.delenv("TRELLO_API_KEY", raising=False)
    monkeypatch.delenv("TRELLO_API_TOKEN", raising=False)

    with pytest.raises(ValueError, match="Trello API key and token must be set as environment variables."):
        get_board_data("board123")

def test_get_board_data_http_error(mock_env_vars, mock_requests_get):
    mock_requests_get.return_value.status_code = 404
    mock_requests_get.return_value.raise_for_status.side_effect = requests.exceptions.HTTPError

    with pytest.raises(requests.exceptions.HTTPError):
        get_board_data("board123")
