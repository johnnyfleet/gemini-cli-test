from datetime import datetime, timedelta
from collections import defaultdict

def calculate_cfd(board_data: dict) -> list:
    """
    Calculates the Cumulative Flow Diagram data from Trello board data.

    Args:
        board_data (dict): A dictionary containing the Trello board's lists, cards, and actions.
                           Expected keys: "lists", "cards", "actions".

    Returns:
        list: A list of dictionaries, where each dictionary represents a day's CFD data.
              Each dictionary will have a "date" key and keys for each list name,
              with values representing the cumulative count of cards in that list on that date.
    """
    lists = board_data["lists"]
    cards = board_data["cards"]
    actions = board_data["actions"]

    list_names = {lst["id"]: lst["name"] for lst in lists}
    list_order = [lst["id"] for lst in lists]

    # Determine the date range
    all_dates = set()
    for card in cards:
        all_dates.add(datetime.fromisoformat(card["dateLastActivity"][:-5]).date())
    for action in actions:
        all_dates.add(datetime.fromisoformat(action["date"][:-5]).date())

    if not all_dates:
        return []

    min_date = min(all_dates)
    max_date = max(all_dates)

    # Sort actions by date
    sorted_actions = sorted(actions, key=lambda x: x["date"])

    cfd_list = []
    
    current_date = min_date
    while current_date <= max_date:
        # Initialize card positions for the current day
        # card_id -> list_id
        daily_card_positions = {} 

        # Determine initial position for all cards that are "active" by current_date
        for card in cards:
            card_last_activity_date = datetime.fromisoformat(card["dateLastActivity"][:-5]).date()
            if card_last_activity_date <= current_date:
                daily_card_positions[card["id"]] = card["idList"]
                if card.get("closed"):
                    daily_card_positions[card["id"]] = "done_archived"
        
        # Apply actions up to and including the current_date
        for action in sorted_actions:
            action_date = datetime.fromisoformat(action["date"][:-5]).date()
            if action_date <= current_date:
                card_id = action["data"]["card"]["id"]
                # Only update if the card is already being tracked for this day
                if card_id in daily_card_positions:
                    new_list_id = action["data"]["listAfter"]["id"]
                    daily_card_positions[card_id] = new_list_id
        
        # Count cards in each list for the current day
        daily_counts = defaultdict(int)
        for card_id, list_id in daily_card_positions.items():
            # Check if the card is archived and should be counted as "Done"
            card_is_closed = False
            for card in cards: # Find the original card data
                if card["id"] == card_id:
                    card_is_closed = card.get("closed", False)
                    break
            
            if card_is_closed: # If the card is closed, it's "Done"
                daily_counts["Done"] += 1
            elif list_id in list_names:
                daily_counts[list_names[list_id]] += 1
        
        # Create entry for the current day
        entry = {"date": current_date.isoformat()}
        
        # Ensure consistent order of lists and include "Done"
        ordered_list_names = [list_names[list_id] for list_id in list_order]
        if "Done" in ordered_list_names:
            ordered_list_names.remove("Done")
            ordered_list_names.append("Done")
        else: # If "Done" list doesn't exist in Trello, but we have archived cards
            ordered_list_names.append("Done")

        for list_name in ordered_list_names:
            entry[list_name] = daily_counts[list_name]
        
        cfd_list.append(entry)
        current_date += timedelta(days=1)

    return cfd_list