import React, { useState } from 'react';
import axios from 'axios';
import './App.css';

function App() {
  const [message, setMessage] = useState('');
  const [chatHistory, setChatHistory] = useState([]);
  const [userId, setUserId] = useState('user1');

  const sendMessage = async () => {
    if (!message.trim()) return;

    const newMessage = { user: message, bot: 'Thinking...' };
    setChatHistory([...chatHistory, newMessage]);
    setMessage('');

    try {
      const response = await axios.post('http://localhost:8000/api/chat', {
        user_id: userId,
        message: message
      });
      newMessage.bot = response.data.response;
      setChatHistory([...chatHistory, newMessage]);
    } catch (error) {
      newMessage.bot = 'Error: ' + error.message;
      setChatHistory([...chatHistory, newMessage]);
    }
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>FLAI - Financial & Logistics AI Assistant</h1>
      </header>
      <div className="chat-container">
        <div className="chat-history">
          {chatHistory.map((chat, index) => (
            <div key={index} className="chat-message">
              <div className="user-message">You: {chat.user}</div>
              <div className="bot-message">FLAI: {chat.bot}</div>
            </div>
          ))}
        </div>
        <div className="chat-input">
          <input
            type="text"
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && sendMessage()}
            placeholder="Type your message..."
          />
          <button onClick={sendMessage}>Send</button>
        </div>
      </div>
    </div>
  );
}

export default App;
