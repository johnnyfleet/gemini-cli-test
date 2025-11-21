import os
import requests

def get_board_data(board_id: str) -> dict:
    """
    Fetches all relevant data (lists, cards, and actions) for a given Trello board.

    Args:
        board_id (str): The ID of the Trello board.

    Returns:
        dict: A dictionary containing the board's lists, cards, and actions.

    Raises:
        ValueError: If Trello API key or token are not set as environment variables.
        requests.exceptions.RequestException: For any errors during the API request.
    """
    trello_api_key = os.environ.get("TRELLO_API_KEY")
    trello_api_token = os.environ.get("TRELLO_API_TOKEN")
    base_url = "https://api.trello.com/1"

    if not trello_api_key or not trello_api_token:
        raise ValueError("Trello API key and token must be set as environment variables.")

    url = f"{base_url}/boards/{board_id}"
    params = {
        "key": trello_api_key,
        "token": trello_api_token,
        "lists": "all",  # Fetch all lists, including closed ones
        "cards": "all",  # Fetch all cards, including closed ones
        "actions": "all", # Fetch all actions
        "action_fields": "date,data",
        "card_fields": "idList,name,dateLastActivity,closed",
        "list_fields": "name,pos",
    }
    response = requests.get(url, params=params)
    response.raise_for_status()
    return response.json()
