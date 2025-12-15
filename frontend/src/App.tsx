import React, { useState, useEffect } from 'react';
import './App.css';

function App() {
  const [health, setHealth] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetch('/health')
      .then(res => res.json())
      .then(data => {
        setHealth(data);
        setLoading(false);
      })
      .catch(err => {
        setError(err.message);
        setLoading(false);
      });
  }, []);

  return (
    <div className="App">
      <header className="App-header">
        <h1>🐝 FreeBee</h1>
        <p>Schedule Management System</p>
      </header>

      <main className="App-main">
        <div className="status-card">
          <h2>Backend Status</h2>
          {loading && <p>Checking backend...</p>}
          {error && <p className="error">❌ Backend not running: {error}</p>}
          {health && (
            <div className="success">
              <p>✅ Backend is running</p>
              <pre>{JSON.stringify(health, null, 2)}</pre>
            </div>
          )}
        </div>

        <div className="info-card">
          <h3>Quick Start</h3>
          <ol>
            <li>Start backend: <code>docker compose -f docker-compose.light.yml up backend</code></li>
            <li>Backend API: <a href="http://localhost:8000/docs" target="_blank" rel="noopener noreferrer">http://localhost:8000/docs</a></li>
            <li>Frontend: <code>npm start</code> (already running!)</li>
          </ol>
        </div>
      </main>
    </div>
  );
}

export default App;
