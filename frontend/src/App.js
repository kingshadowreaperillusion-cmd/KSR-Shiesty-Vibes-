import React, { useState, useEffect } from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import './App.css';
import Dashboard from './components/Dashboard';
import Editor from './components/Editor';
import Login from './components/Login';
import { Toaster } from 'sonner';
import { CommandProvider, useCommandHandler } from './components/CommandHandler';
import CommandBox from './components/CommandBox';

function AppContent() {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [showCommandBox, setShowCommandBox] = useState(false);
  const { commandBoxOpen, closeCommandBox, handleCommand } = useCommandHandler();

  useEffect(() => {
    // Check if user is logged in
    const storedUser = localStorage.getItem('user');
    if (storedUser) {
      setUser(JSON.parse(storedUser));
      
      // Show command box on first login (optional)
      const hasSeenCommandBox = localStorage.getItem('seen_command_box');
      if (!hasSeenCommandBox) {
        setTimeout(() => setShowCommandBox(true), 500);
        localStorage.setItem('seen_command_box', 'true');
      }
    }
    setLoading(false);
  }, []);

  const handleLogin = (userData) => {
    setUser(userData);
  };

  const handleLogout = () => {
    localStorage.removeItem('user');
    setUser(null);
  };

  if (loading) {
    return (
      <div className="h-screen bg-slate-950 flex items-center justify-center">
        <p className="text-white">Loading...</p>
      </div>
    );
  }

  return (
    <div className="App">
      <BrowserRouter>
        <Routes>
          <Route
            path="/login"
            element={user ? <Navigate to="/" /> : <Login onLogin={handleLogin} />}
          />
          <Route
            path="/"
            element={user ? <Dashboard user={user} onLogout={handleLogout} /> : <Navigate to="/login" />}
          />
          <Route
            path="/editor/:projectId"
            element={user ? <Editor user={user} /> : <Navigate to="/login" />}
          />
          <Route path="*" element={<Navigate to="/" />} />
        </Routes>
      </BrowserRouter>
      
      {/* Command Box */}
      {user && (
        <CommandBox
          open={commandBoxOpen || showCommandBox}
          onClose={() => {
            closeCommandBox();
            setShowCommandBox(false);
          }}
          onCommand={handleCommand}
        />
      )}
      
      <Toaster position="top-right" theme="dark" />
    </div>
  );
}

function App() {
  return (
    <CommandProvider>
      <AppContent />
    </CommandProvider>
  );
}

export default App;