import React, { useState, useEffect } from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import './App.css';
import Dashboard from './components/Dashboard';
import Editor from './components/Editor';
import Login from './components/Login';
import SecurityDashboard from './components/SecurityDashboard';
import AppHub from './components/AppHub';
import { Toaster } from 'sonner';
import { CommandProvider, useCommandHandler } from './components/CommandHandler';
import CommandBox from './components/CommandBox';

function AppRoutes({ user, onLogin, onLogout }) {
  const [showCommandBox, setShowCommandBox] = useState(false);
  const { commandBoxOpen, closeCommandBox, handleCommand } = useCommandHandler();

  useEffect(() => {
    // Show command box on first login (optional)
    if (user) {
      const hasSeenCommandBox = localStorage.getItem('seen_command_box');
      if (!hasSeenCommandBox) {
        setTimeout(() => setShowCommandBox(true), 500);
        localStorage.setItem('seen_command_box', 'true');
      }
    }
  }, [user]);

  return (
    <>
      <Routes>
        <Route
          path="/login"
          element={user ? <Navigate to="/" /> : <Login onLogin={onLogin} />}
        />
        <Route
          path="/"
          element={user ? <Dashboard user={user} onLogout={onLogout} /> : <Navigate to="/login" />}
        />
        <Route
          path="/editor/:projectId"
          element={user ? <Editor user={user} /> : <Navigate to="/login" />}
        />
        <Route
          path="/security"
          element={user ? <SecurityDashboard /> : <Navigate to="/login" />}
        />
        <Route
          path="/hub"
          element={user ? <AppHub /> : <Navigate to="/login" />}
        />
        <Route
          path="/hub/*"
          element={user ? <AppHub /> : <Navigate to="/login" />}
        />
        <Route path="*" element={<Navigate to="/" />} />
      </Routes>
      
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
    </>
  );
}

function AppContent() {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Check if user is logged in and validate token
    const validateSession = async () => {
      const storedUser = localStorage.getItem('user');
      const token = localStorage.getItem('token');
      
      if (storedUser && token) {
        try {
          // Validate token with backend
          const response = await fetch(`${process.env.REACT_APP_BACKEND_URL}/api/auth/me`, {
            headers: {
              'Authorization': `Bearer ${token}`
            }
          });
          
          if (response.ok) {
            // Token is valid, use stored user
            setUser(JSON.parse(storedUser));
          } else {
            // Token is invalid or expired, clear session
            console.log('Session expired or invalid, clearing...');
            localStorage.removeItem('user');
            localStorage.removeItem('token');
          }
        } catch (error) {
          console.error('Session validation failed:', error);
          // Network error - keep user logged in if they have stored data
          // This allows offline-first behavior
          setUser(JSON.parse(storedUser));
        }
      }
      setLoading(false);
    };
    
    validateSession();
  }, []);

  const handleLogin = (userData) => {
    setUser(userData);
  };

  const handleLogout = () => {
    localStorage.removeItem('user');
    localStorage.removeItem('token');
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
    <CommandProvider>
      <AppRoutes user={user} onLogin={handleLogin} onLogout={handleLogout} />
    </CommandProvider>
  );
}

function App() {
  return (
    <div className="App">
      <BrowserRouter>
        <AppContent />
      </BrowserRouter>
      <Toaster position="top-right" theme="dark" />
    </div>
  );
}

export default App;