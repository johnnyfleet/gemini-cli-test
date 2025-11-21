import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { vi } from 'vitest';
import App from './App';

// Mock the fetch API
const mockFetch = vi.fn();
global.fetch = mockFetch;

describe('App', () => {
  beforeEach(() => {
    mockFetch.mockClear();
  });

  test('renders the main heading', () => {
    render(<App />);
    expect(screen.getByRole('heading', { name: /Cumulative Flow Diagram/i })).toBeInTheDocument();
  });

  test('displays initial message when no board ID is entered', () => {
    render(<App />);
    expect(screen.getByText(/Please enter a Trello Board ID to view the Cumulative Flow Diagram./i)).toBeInTheDocument();
  });

  test('fetches CFD data when a board ID is entered and button is clicked', async () => {
    const mockCfdData = [
      { date: '2023-01-01', 'To Do': 1, 'In Progress': 0, 'Done': 0 },
      { date: '2023-01-02', 'To Do': 0, 'In Progress': 1, 'Done': 0 },
    ];

    mockFetch.mockResolvedValueOnce({
      ok: true,
      json: () => Promise.resolve(mockCfdData),
    });

    render(<App />);
    const input = screen.getByPlaceholderText(/Enter Trello Board ID/i);
    const button = screen.getByRole('button', { name: /Load CFD/i });

    await userEvent.type(input, 'testBoardId');
    await userEvent.click(button);

    expect(mockFetch).toHaveBeenCalledTimes(1);
    expect(mockFetch).toHaveBeenCalledWith('http://localhost:8000/api/cfd/testBoardId');

    await waitFor(() => {
      expect(screen.queryByText(/No data available for this board./i)).not.toBeInTheDocument();
      expect(screen.getByText(/To Do/i)).toBeInTheDocument(); // Check for legend item
      expect(screen.getByText(/In Progress/i)).toBeInTheDocument(); // Check for legend item
    });
  });

  test('displays error message on fetch failure', async () => {
    mockFetch.mockResolvedValueOnce({
      ok: false,
      status: 500,
      statusText: 'Internal Server Error',
    });

    render(<App />);
    const input = screen.getByPlaceholderText(/Enter Trello Board ID/i);
    const button = screen.getByRole('button', { name: /Load CFD/i });

    await userEvent.type(input, 'invalidBoardId');
    await userEvent.click(button);

    await waitFor(() => {
      expect(screen.getByText(/Error: HTTP error! status: 500/i)).toBeInTheDocument();
    });
  });

  test('displays "No data available" when fetch returns empty array', async () => {
    mockFetch.mockResolvedValueOnce({
      ok: true,
      json: () => Promise.resolve([]),
    });

    render(<App />);
    const input = screen.getByPlaceholderText(/Enter Trello Board ID/i);
    const button = screen.getByRole('button', { name: /Load CFD/i });

    await userEvent.type(input, 'emptyBoardId');
    await userEvent.click(button);

    await waitFor(() => {
      expect(screen.getByText(/No data available for this board./i)).toBeInTheDocument();
    });
  });
});
