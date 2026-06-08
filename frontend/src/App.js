import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './App.css';

const API_URL = 'http://localhost:8000';

function App() {
  const [chapters, setChapters] = useState([]);
  const [selectedChapter, setSelectedChapter] = useState('');
  const [bookContent, setBookContent] = useState([]);
  const [stats, setStats] = useState(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetchChapters();
    fetchStats();
  }, []);

  const fetchChapters = async () => {
    try {
      const response = await axios.get(`${API_URL}/api/chapters`);
      setChapters(response.data);
    } catch (error) {
      console.error('Error fetching chapters:', error);
    }
  };

  const fetchStats = async () => {
    try {
      const response = await axios.get(`${API_URL}/api/stats`);
      setStats(response.data);
    } catch (error) {
      console.error('Error fetching stats:', error);
    }
  };

  const fetchBookContent = async (chapter) => {
    setLoading(true);
    try {
      const response = await axios.get(`${API_URL}/api/book/${chapter}`);
      setBookContent(response.data);
      setSelectedChapter(chapter);
    } catch (error) {
      console.error('Error fetching book content:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = async () => {
    if (!searchQuery.trim()) return;
    setLoading(true);
    try {
      const response = await axios.get(`${API_URL}/api/search?q=${searchQuery}`);
      setSearchResults(response.data);
    } catch (error) {
      console.error('Error searching:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="App">
      <header className="header">
        <h1>Kent Repertory</h1>
        {stats && (
          <div className="stats">
            <span>{stats.total_symptoms} Symptoms</span>
            <span>{stats.total_medicines} Medicines</span>
            <span>{stats.total_chapters} Chapters</span>
          </div>
        )}
      </header>

      <div className="container">
        <div className="sidebar">
          <h2>Chapters</h2>
          <div className="search-box">
            <input
              type="text"
              placeholder="Search symptoms..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
            />
            <button onClick={handleSearch}>Search</button>
          </div>

          {searchResults.length > 0 && (
            <div className="search-results">
              <h3>Search Results</h3>
              {searchResults.map((symptom) => (
                <div key={symptom.rco} className="search-result-item">
                  <strong>{symptom.chapter}</strong>: {symptom.rubric}
                  <div className="medicines-preview">
                    {symptom.medicines.slice(0, 5).join(', ')}
                    {symptom.medicines.length > 5 && '...'}
                  </div>
                </div>
              ))}
            </div>
          )}

          <ul className="chapter-list">
            {chapters.map((chapter) => (
              <li
                key={chapter}
                className={selectedChapter === chapter ? 'active' : ''}
                onClick={() => fetchBookContent(chapter)}
              >
                {chapter}
              </li>
            ))}
          </ul>
        </div>

        <div className="main-content">
          {loading ? (
            <div className="loading">Loading...</div>
          ) : selectedChapter ? (
            <div className="book-content">
              <h2>{selectedChapter}</h2>
              <div className="book-entries">
                {bookContent.map((entry, index) => (
                  <div
                    key={index}
                    className={`book-entry ${entry.line.includes('.') && !entry.line.includes(':') ? 'medicines' : 'rubric'}`}
                  >
                    {entry.line}
                  </div>
                ))}
              </div>
            </div>
          ) : (
            <div className="placeholder">
              <p>Select a chapter to view its content</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default App;
