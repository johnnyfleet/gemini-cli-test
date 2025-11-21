from fastapi.testclient import TestClient
from backend.main import app
from unittest.mock import patch
import pytest
import requests

client = TestClient(app)

@pytest.fixture
def mock_trello_get_board_data(mocker):
    return mocker.patch("backend.trello.get_board_data")

@pytest.fixture
def mock_cfd_calculator_calculate_cfd(mocker):
    return mocker.patch("backend.cfd_calculator.calculate_cfd")

def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"Hello": "World"}

def test_get_cfd_data_success(mock_trello_get_board_data, mock_cfd_calculator_calculate_cfd):
    mock_trello_get_board_data.return_value = {"some": "board_data"}
    mock_cfd_calculator_calculate_cfd.return_value = [{"date": "2023-01-01", "Done": 5}]

    response = client.get("/api/cfd/test_board_id")
    assert response.status_code == 200
    assert response.json() == [{"date": "2023-01-01", "Done": 5}]
    mock_trello_get_board_data.assert_called_once_with("test_board_id")
    mock_cfd_calculator_calculate_cfd.assert_called_once_with({"some": "board_data"})

def test_get_cfd_data_trello_value_error(mock_trello_get_board_data):
    mock_trello_get_board_data.side_effect = ValueError("Missing API credentials")
    response = client.get("/api/cfd/test_board_id")
    assert response.status_code == 400
    assert response.json() == {"detail": "Missing API credentials"}

def test_get_cfd_data_trello_http_error(mock_trello_get_board_data):
    mock_trello_get_board_data.side_effect = requests.exceptions.RequestException("Network error")
    response = client.get("/api/cfd/test_board_id")
    assert response.status_code == 500
    assert response.json() == {"detail": "Error fetching data from Trello: Network error"}

def test_get_cfd_data_unexpected_error(mock_trello_get_board_data):
    mock_trello_get_board_data.side_effect = Exception("Something went wrong")
    response = client.get("/api/cfd/test_board_id")
    assert response.status_code == 500
    assert response.json() == {"detail": "An unexpected error occurred: Something went wrong"}

def test_get_trello_board_data_success(mock_trello_get_board_data):
    mock_trello_get_board_data.return_value = {"id": "board123", "name": "Test Board"}
    response = client.get("/api/trello/board123")
    assert response.status_code == 200
    assert response.json() == {"id": "board123", "name": "Test Board"}
    mock_trello_get_board_data.assert_called_once_with("board123")

def test_get_trello_board_data_missing_env_vars(mock_trello_get_board_data):
    mock_trello_get_board_data.side_effect = ValueError("Trello API key and token must be set")
    response = client.get("/api/trello/board123")
    assert response.status_code == 400
    assert response.json() == {"detail": "Trello API key and token must be set"}

def test_get_trello_board_data_http_error(mock_trello_get_board_data):
    mock_trello_get_board_data.side_effect = requests.exceptions.RequestException("Trello network error")
    response = client.get("/api/trello/board123")
    assert response.status_code == 500
    assert response.json() == {"detail": "Error fetching data from Trello: Trello network error"}
