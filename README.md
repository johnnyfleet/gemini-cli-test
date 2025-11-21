# Trello Cumulative Flow Diagram (CFD) Visualizer

This project provides a web application to generate an interactive Cumulative Flow Diagram (CFD) based on data from a Trello board. It helps visualize the flow of work, identify bottlenecks, and understand lead times by tracking card movements across Trello lists.

## Features

*   **Interactive CFD:** Visualize the cumulative flow of cards through your Trello board states.
*   **Trello Integration:** Fetches real-time data from your Trello boards using the Trello API.
*   **State Mapping:** Trello lists (columns) are mapped to states in the CFD.
*   **"Done" State Handling:** Configures a "Done" column as the final state, including archived cards in the "Done" count.
*   **Configurable Board ID:** Easily switch between different Trello boards by providing their ID.
*   **Reproducible Development Environment:** Uses Nix flakes and `direnv` for consistent setup.

## Architecture

The application consists of two main components:

*   **Backend (FastAPI):** A Python-based API service responsible for:
    *   Interacting with the Trello API to fetch board data (lists, cards, actions).
    *   Processing raw Trello data into a format suitable for CFD calculation.
    *   Calculating the cumulative flow data based on card movements and states.
    *   Exposing API endpoints for the frontend to consume.
*   **Frontend (React with TypeScript & Tailwind CSS):** A modern web interface that:
    *   Provides a user interface to input Trello board IDs.
    *   Fetches CFD data from the FastAPI backend.
    *   Renders the interactive Cumulative Flow Diagram using a charting library (Recharts).

## Prerequisites

Before you begin, ensure you have the following installed:

*   **Nix:** A powerful package manager (recommended for reproducible environment).
*   **direnv:** Integrates with your shell to load/unload environment variables based on the current directory.
*   **Trello API Key and Token:** You will need these to access your Trello boards. You can obtain them from the [Trello Developer API Keys page](https://trello.com/app-key).

## Getting Started

Follow these steps to set up and run the project locally.

### 1. Clone the Repository

```bash
git clone <repository_url>
cd <repository_name>
```

### 2. Environment Setup

This project uses [Nix flakes](https://nixos.org/manual/nix/stable/command-ref/new-cli/nix-flake.html) and [direnv](https://direnv.net/) to create a reproducible development environment.

#### Initialize direnv

If you haven't already, allow `direnv` to manage your environment for this project:

```bash
direnv allow
```

This command will set up the development shell defined in `flake.nix`, installing all necessary tools and dependencies (Python, Node.js, npm, etc.).

#### Configure Trello API Credentials

Create a `.env` file in the root directory of the project (if it doesn't exist) and fill in your Trello API Key and Token:

```ini
# .env
TRELLO_API_KEY="YOUR_TRELLO_API_KEY"
TRELLO_API_TOKEN="YOUR_TRELLO_API_TOKEN"
```
**Important:** Replace `YOUR_TRELLO_API_KEY` and `YOUR_TRELLO_API_TOKEN` with your actual credentials. This file is ignored by Git (`.gitignore`) to prevent sensitive information from being committed. An `.env_example` file is provided for reference.

### 3. Install Dependencies

The `direnv allow` command should have already set up the Python virtual environment and installed backend dependencies. For the frontend, you'll need to install Node.js packages.

#### Backend Dependencies (Python)

These are installed automatically when `direnv` activates the shell.

#### Frontend Dependencies (Node.js)

Navigate to the `frontend` directory and install the Node.js dependencies:

```bash
cd frontend
nix develop -c bash -c "npm install"
cd ..
```

### 4. Running the Backend Server

Open a new terminal, navigate to the project's root directory, and ensure your `direnv` environment is loaded. Then, start the FastAPI backend:

```bash
cd backend
source ../.venv/bin/activate # Activate the Python virtual environment
uvicorn main:app --reload
```
The backend API will be available at `http://localhost:8000`.

### 5. Running the Frontend Development Server

Open another new terminal, navigate to the project's root directory, and ensure your `direnv` environment is loaded. Then, start the React development server:

```bash
cd frontend
nix develop -c bash -c "npm run dev"
```
The frontend application will be available at `http://localhost:5173`.

## Usage

1.  Open your web browser and navigate to `http://localhost:5173`.
2.  In the input field, enter the ID of your Trello board. You can find the board ID in the URL of your Trello board (e.g., `https://trello.com/b/YOUR_BOARD_ID/board-name`).
3.  Click the "Load CFD" button to fetch the data and display the Cumulative Flow Diagram.

## Testing

### Backend Tests

To run the backend tests, navigate to the project's root directory and execute:

```bash
source .venv/bin/activate
pytest backend
```

### Frontend Tests

To run the frontend tests, navigate to the `frontend` directory and execute:

```bash
cd frontend
nix develop -c bash -c "npm test"
cd ..
```

## API Documentation

The FastAPI backend automatically generates OpenAPI (Swagger UI) documentation. Once the backend server is running, you can access it at:

*   **Swagger UI:** `http://localhost:8000/docs`
*   **ReDoc:** `http://localhost:8000/redoc`
