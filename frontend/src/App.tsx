import { useEffect, useState } from 'react';
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, Legend } from 'recharts';

function App() {
  const [data, setData] = useState([]);
  const [boardId, setBoardId] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const fetchCfdData = async () => {
    if (!boardId) return;
    setLoading(true);
    setError(null);
    try {
      const response = await fetch(`http://localhost:8000/api/cfd/${boardId}`);
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      const result = await response.json();
      setData(result);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    // Optionally fetch data on initial load if a default boardId is set
    // fetchCfdData();
  }, []);

  // Extract all unique keys from the data for the Area components, excluding 'date'
  const allKeys = data.reduce((keys, item) => {
    Object.keys(item).forEach(key => {
      if (key !== 'date' && !keys.includes(key)) {
        keys.push(key);
      }
    });
    return keys;
  }, []);

  // Assign a color to each key for the chart
  const colors = ['#8884d8', '#82ca9d', '#ffc658', '#a4de6c', '#d0ed57', '#83a6ed', '#8dd1e1'];
  const getColor = (index) => colors[index % colors.length];

  return (
    <div className="p-8">
      <h1 className="text-3xl font-bold mb-4">Cumulative Flow Diagram</h1>
      <div className="mb-4">
        <input
          type="text"
          className="border p-2 mr-2 rounded text-black"
          placeholder="Enter Trello Board ID"
          value={boardId}
          onChange={(e) => setBoardId(e.target.value)}
        />
        <button
          className="bg-blue-500 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded"
          onClick={fetchCfdData}
          disabled={loading}
        >
          {loading ? 'Loading...' : 'Load CFD'}
        </button>
      </div>

      {error && <p className="text-red-500 mb-4">Error: {error}</p>}
      {data.length > 0 ? (
        <AreaChart
          width={1000}
          height={500}
          data={data}
          margin={{
            top: 10,
            right: 30,
            left: 0,
            bottom: 0,
          }}
        >
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="date" />
          <YAxis />
          <Tooltip />
          <Legend />
          {allKeys.map((key, index) => (
            <Area
              key={key}
              type="monotone"
              dataKey={key}
              stackId="1"
              stroke={getColor(index)}
              fill={getColor(index)}
            />
          ))}
        </AreaChart>
      ) : (
        !loading && !error && boardId && <p>No data available for this board.</p>
      )}
       {data.length === 0 && !loading && !error && !boardId && <p>Please enter a Trello Board ID to view the Cumulative Flow Diagram.</p>}
    </div>
  );
}

export default App;

