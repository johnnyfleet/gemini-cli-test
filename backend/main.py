from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from . import trello
from . import cfd_calculator
import requests

app = FastAPI()

# Add CORS middleware to allow requests from the frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Adjust this to your frontend's origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")

def read_root():

    """

    Root endpoint for the API.

    Returns a simple greeting.

    """

    return {"Hello": "World"}



@app.get("/api/cfd/{board_id}")

def get_cfd_data(board_id: str):

    """

    Retrieves the Cumulative Flow Diagram (CFD) data for a given Trello board.



    Args:

        board_id (str): The ID of the Trello board.



    Returns:

        list: A list of dictionaries, where each dictionary represents a day's CFD data.

    """

    try:

        board_data = trello.get_board_data(board_id)

        cfd_data = cfd_calculator.calculate_cfd(board_data)

        return cfd_data

    except ValueError as e:

        raise HTTPException(status_code=400, detail=str(e))

    except requests.exceptions.RequestException as e:

        raise HTTPException(status_code=500, detail=f"Error fetching data from Trello: {e}")

    except Exception as e:

        raise HTTPException(status_code=500, detail=f"An unexpected error occurred: {e}")



@app.get("/api/trello/{board_id}")

def get_trello_board_data(board_id: str):

    """

    Retrieves raw data for a given Trello board.



    Args:

        board_id (str): The ID of the Trello board.



    Returns:

        dict: The raw JSON data from the Trello API for the specified board.

    """

    try:

        return trello.get_board_data(board_id)

    except ValueError as e:

        raise HTTPException(status_code=400, detail=str(e))

    except requests.exceptions.RequestException as e:

        raise HTTPException(status_code=500, detail=f"Error fetching data from Trello: {e}")

    except Exception as e:

        raise HTTPException(status_code=500, detail=f"An unexpected error occurred: {e}")
