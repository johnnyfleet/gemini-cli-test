from backend.cfd_calculator import calculate_cfd
from datetime import datetime, timedelta

def test_calculate_cfd_empty_data():
    board_data = {
        "lists": [],
        "cards": [],
        "actions": []
    }
    cfd = calculate_cfd(board_data)
    assert cfd == []

def test_calculate_cfd_single_card_no_movement():
    board_data = {
        "lists": [
            {"id": "list1", "name": "To Do", "pos": 1},
            {"id": "list2", "name": "Done", "pos": 2}
        ],
        "cards": [
            {"id": "card1", "idList": "list1", "name": "Task 1", "dateLastActivity": "2023-01-01T12:00:00.000Z", "closed": False}
        ],
        "actions": []
    }
    cfd = calculate_cfd(board_data)
    assert len(cfd) == 1
    assert cfd[0]["date"] == "2023-01-01"
    assert cfd[0]["To Do"] == 1
    assert cfd[0]["Done"] == 0

def test_calculate_cfd_single_card_movement():
    board_data = {
        "lists": [
            {"id": "list1", "name": "To Do", "pos": 1},
            {"id": "list2", "name": "In Progress", "pos": 2},
            {"id": "list3", "name": "Done", "pos": 3}
        ],
        "cards": [
            {"id": "card1", "idList": "list1", "name": "Task 1", "dateLastActivity": "2023-01-01T12:00:00.000Z", "closed": False}
        ],
        "actions": [
            {
                "date": "2023-01-02T10:00:00.000Z",
                "data": {
                    "card": {"id": "card1"},
                    "listBefore": {"id": "list1"},
                    "listAfter": {"id": "list2"}
                }
            },
            {
                "date": "2023-01-03T10:00:00.000Z",
                "data": {
                    "card": {"id": "card1"},
                    "listBefore": {"id": "list2"},
                    "listAfter": {"id": "list3"}
                }
            }
        ]
    }
    cfd = calculate_cfd(board_data)
    assert len(cfd) == 3
    assert cfd[0]["date"] == "2023-01-01"
    assert cfd[0]["To Do"] == 1
    assert cfd[0]["In Progress"] == 0
    assert cfd[0]["Done"] == 0

    assert cfd[1]["date"] == "2023-01-02"
    assert cfd[1]["To Do"] == 0
    assert cfd[1]["In Progress"] == 1
    assert cfd[1]["Done"] == 0

    assert cfd[2]["date"] == "2023-01-03"
    assert cfd[2]["To Do"] == 0
    assert cfd[2]["In Progress"] == 0
    assert cfd[2]["Done"] == 1

def test_calculate_cfd_archived_card():
    board_data = {
        "lists": [
            {"id": "list1", "name": "To Do", "pos": 1},
            {"id": "list2", "name": "Done", "pos": 2}
        ],
        "cards": [
            {"id": "card1", "idList": "list1", "name": "Task 1", "dateLastActivity": "2023-01-01T12:00:00.000Z", "closed": True}
        ],
        "actions": []
    }
    cfd = calculate_cfd(board_data)
    assert len(cfd) == 1
    assert cfd[0]["date"] == "2023-01-01"
    assert cfd[0]["To Do"] == 0
    assert cfd[0]["Done"] == 1

def test_calculate_cfd_multiple_cards_and_movements():
    board_data = {
        "lists": [
            {"id": "list1", "name": "Backlog", "pos": 1},
            {"id": "list2", "name": "In Progress", "pos": 2},
            {"id": "list3", "name": "Review", "pos": 3},
            {"id": "list4", "name": "Done", "pos": 4}
        ],
        "cards": [
            {"id": "cardA", "idList": "list1", "name": "Card A", "dateLastActivity": "2023-01-01T08:00:00.000Z", "closed": False},
            {"id": "cardB", "idList": "list1", "name": "Card B", "dateLastActivity": "2023-01-01T09:00:00.000Z", "closed": False},
            {"id": "cardC", "idList": "list2", "name": "Card C", "dateLastActivity": "2023-01-02T10:00:00.000Z", "closed": False},
        ],
        "actions": [
            {
                "date": "2023-01-02T11:00:00.000Z",
                "data": {"card": {"id": "cardA"}, "listBefore": {"id": "list1"}, "listAfter": {"id": "list2"}}
            },
            {
                "date": "2023-01-03T12:00:00.000Z",
                "data": {"card": {"id": "cardB"}, "listBefore": {"id": "list1"}, "listAfter": {"id": "list2"}}
            },
            {
                "date": "2023-01-04T13:00:00.000Z",
                "data": {"card": {"id": "cardA"}, "listBefore": {"id": "list2"}, "listAfter": {"id": "list4"}}
            },
            {
                "date": "2023-01-04T14:00:00.000Z",
                "data": {"card": {"id": "cardC"}, "listBefore": {"id": "list2"}, "listAfter": {"id": "list3"}}
            },
        ]
    }
    cfd = calculate_cfd(board_data)

    assert len(cfd) == 4

    # Day 1: 2023-01-01
    assert cfd[0]["date"] == "2023-01-01"
    assert cfd[0]["Backlog"] == 2
    assert cfd[0]["In Progress"] == 0
    assert cfd[0]["Review"] == 0
    assert cfd[0]["Done"] == 0

    # Day 2: 2023-01-02
    assert cfd[1]["date"] == "2023-01-02"
    assert cfd[1]["Backlog"] == 1 # Card B
    assert cfd[1]["In Progress"] == 2 # Card A, Card C
    assert cfd[1]["Review"] == 0
    assert cfd[1]["Done"] == 0

    # Day 3: 2023-01-03
    assert cfd[2]["date"] == "2023-01-03"
    assert cfd[2]["Backlog"] == 0
    assert cfd[2]["In Progress"] == 3 # Card A, Card B, Card C
    assert cfd[2]["Review"] == 0
    assert cfd[2]["Done"] == 0

    # Day 4: 2023-01-04
    assert cfd[3]["date"] == "2023-01-04"
    assert cfd[3]["Backlog"] == 0
    assert cfd[3]["In Progress"] == 1 # Card B
    assert cfd[3]["Review"] == 1 # Card C
    assert cfd[3]["Done"] == 1 # Card A
