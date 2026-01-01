import React, { useState, useEffect, useRef } from 'react';
import { Dialog, DialogContent } from './ui/dialog';
import { Card } from './ui/card';
import { Zap, Sparkles, Crown, Skull, User, Command } from 'lucide-react';
import { toast } from 'sonner';

const AI_TEAM = {
  dooski: {
    name: 'Dooski_ai',
    icon: '🤖',
    color: 'from-blue-500 to-cyan-500',
    role: 'Agent',
    tagline: 'Fast code implementation',
    description: 'Gets things done. Action-oriented.',
    emoji: <Zap className="h-5 w-5" />
  },
  drewski: {
    name: 'Drewski_ai',
    icon: '🎓',
    color: 'from-green-500 to-emerald-500',
    role: 'Assistant',
    tagline: 'Learning & explanations',
    description: 'Patient educator. Clear explanations.',
    emoji: <Sparkles className="h-5 w-5" />
  },
  king: {
    name: 'King Shadow Reaper',
    icon: '👑',
    color: 'from-purple-500 to-pink-500',
    role: 'Architect',
    tagline: 'Architecture & strategic planning',
    description: 'Strategic mastermind. Big picture focus.',
    emoji: <Crown className="h-5 w-5" />
  },
  emperor: {
    name: 'Emperor Reaperus Prime',
    icon: '💀',
    color: 'from-red-900 to-slate-900',
    role: 'Supreme Orchestrator',
    tagline: 'Commands all specialists',
    description: 'Supreme authority. Ultimate coordination.',
    emoji: <Skull className="h-5 w-5" />
  }
};

const EXAMPLE_COMMANDS = [
  'Create a React component with TypeScript',
  '/drewski explain async/await',
  '/king design a microservices architecture',
  '/emperor solve security + performance issues',
  'Build a login form with validation',
  '/dooski fix this bug'
];

const CommandBox = ({ open, onClose, onCommand }) => {
  const [input, setInput] = useState('');
  const [suggestions, setSuggestions] = useState([]);
  const [selectedIndex, setSelectedIndex] = useState(0);
  const [exampleIndex, setExampleIndex] = useState(0);
  const inputRef = useRef(null);

  // Rotate examples
  useEffect(() => {
    if (open) {
      const interval = setInterval(() => {
        setExampleIndex((prev) => (prev + 1) % EXAMPLE_COMMANDS.length);
      }, 3000);
      return () => clearInterval(interval);
    }
  }, [open]);

  // Focus input when opened
  useEffect(() => {
    if (open && inputRef.current) {
      setTimeout(() => inputRef.current?.focus(), 100);
    }
  }, [open]);

  // Parse command and show suggestions
  useEffect(() => {
    if (input.startsWith('/')) {
      const cmd = input.slice(1).toLowerCase();
      const matches = Object.entries(AI_TEAM)
        .filter(([key, ai]) => key.startsWith(cmd) || ai.name.toLowerCase().includes(cmd))
        .map(([key, ai]) => ({ key, ...ai }));
      setSuggestions(matches);
      setSelectedIndex(0);
    } else {
      setSuggestions([]);
    }
  }, [input]);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!input.trim()) return;

    // Parse command
    let aiType = 'dooski'; // Default to Dooski
    let actualCommand = input;

    if (input.startsWith('/')) {
      const parts = input.slice(1).split(' ');
      const cmd = parts[0].toLowerCase();
      
      if (AI_TEAM[cmd]) {
        aiType = cmd;
        actualCommand = parts.slice(1).join(' ');
      } else {
        // Check partial matches
        const match = Object.keys(AI_TEAM).find(key => key.startsWith(cmd));
        if (match) {
          aiType = match;
          actualCommand = parts.slice(1).join(' ');
        }
      }
    }

    // Send command
    if (onCommand) {
      onCommand({
        ai: aiType,
        command: actualCommand,
        original: input
      });
    }

    // Close and reset
    setInput('');
    onClose();
    
    toast.success(`${AI_TEAM[aiType].icon} ${AI_TEAM[aiType].name} is on it!`);
  };

  const handleKeyDown = (e) => {
    if (suggestions.length === 0) return;

    if (e.key === 'ArrowDown') {
      e.preventDefault();
      setSelectedIndex((prev) => (prev + 1) % suggestions.length);
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      setSelectedIndex((prev) => (prev - 1 + suggestions.length) % suggestions.length);
    } else if (e.key === 'Tab') {
      e.preventDefault();
      if (suggestions[selectedIndex]) {
        setInput(`/${suggestions[selectedIndex].key} `);
        setSuggestions([]);
      }
    }
  };

  const selectSuggestion = (key) => {
    setInput(`/${key} `);
    setSuggestions([]);
    inputRef.current?.focus();
  };

  return (
    <Dialog open={open} onOpenChange={onClose}>
      <DialogContent 
        className="max-w-4xl bg-gradient-to-br from-slate-900/95 via-slate-800/95 to-slate-900/95 backdrop-blur-xl border-2 border-purple-500/30 shadow-2xl shadow-purple-500/20"
        onInteractOutside={(e) => e.preventDefault()}
      >
        {/* Header */}
        <div className="text-center space-y-2 mb-6">
          <div className="flex items-center justify-center gap-2">
            <Command className="h-8 w-8 text-purple-400" />
            <h1 className="text-4xl font-bold bg-gradient-to-r from-purple-400 via-pink-400 to-blue-400 bg-clip-text text-transparent">
              KSR SHIESTY VIBES
            </h1>
          </div>
          <p className="text-slate-400 text-lg">AI Command Center</p>
          <p className="text-slate-500 text-sm">Your elite AI team is ready to assist</p>
        </div>

        {/* AI Team Cards */}
        <div className="grid grid-cols-4 gap-3 mb-6">
          {Object.entries(AI_TEAM).map(([key, ai]) => (
            <button
              key={key}
              onClick={() => {
                setInput(`/${key} `);
                inputRef.current?.focus();
              }}
              className="group relative overflow-hidden rounded-xl bg-gradient-to-br from-slate-800/50 to-slate-900/50 p-4 border border-slate-700/50 hover:border-purple-500/50 transition-all duration-300 hover:scale-105"
            >
              <div className={`absolute inset-0 bg-gradient-to-br ${ai.color} opacity-0 group-hover:opacity-10 transition-opacity`} />
              <div className="relative">
                <div className="text-3xl mb-2">{ai.icon}</div>
                <div className="text-xs font-semibold text-white mb-1">/{key}</div>
                <div className="text-xs text-slate-400">{ai.role}</div>
              </div>
            </button>
          ))}
        </div>

        {/* Command Input */}
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="relative">
            <div className="absolute left-4 top-1/2 -translate-y-1/2 text-purple-400">
              <Command className="h-5 w-5" />
            </div>
            <input
              ref={inputRef}
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Type / for commands or describe what you want to build..."
              className="w-full bg-slate-950/50 border-2 border-purple-500/30 rounded-xl py-4 px-12 text-white placeholder:text-slate-500 focus:outline-none focus:border-purple-500/50 focus:ring-2 focus:ring-purple-500/20 transition-all text-lg"
              autoComplete="off"
            />
            {input && (
              <button
                type="button"
                onClick={() => setInput('')}
                className="absolute right-4 top-1/2 -translate-y-1/2 text-slate-500 hover:text-white transition-colors"
              >
                ✕
              </button>
            )}
          </div>

          {/* Suggestions Dropdown */}
          {suggestions.length > 0 && (
            <Card className="bg-slate-950/90 border-slate-700/50 backdrop-blur-sm">
              <div className="p-2">
                {suggestions.map((ai, idx) => (
                  <button
                    key={ai.key}
                    type="button"
                    onClick={() => selectSuggestion(ai.key)}
                    className={`w-full flex items-center gap-3 p-3 rounded-lg transition-colors ${
                      idx === selectedIndex
                        ? 'bg-purple-500/20 border border-purple-500/50'
                        : 'hover:bg-slate-800/50'
                    }`}
                  >
                    <span className="text-2xl">{ai.icon}</span>
                    <div className="flex-1 text-left">
                      <div className="text-sm font-semibold text-white">/{ai.key}</div>
                      <div className="text-xs text-slate-400">{ai.name} - {ai.tagline}</div>
                    </div>
                    {idx === selectedIndex && (
                      <div className="text-xs text-purple-400">Tab ↹</div>
                    )}
                  </button>
                ))}
              </div>
            </Card>
          )}

          {/* Examples */}
          {!input && (
            <div className="space-y-3">
              <div className="text-xs text-slate-500 font-semibold uppercase tracking-wider">Quick Examples:</div>
              <div className="space-y-2">
                {EXAMPLE_COMMANDS.slice(0, 4).map((example, idx) => (
                  <button
                    key={idx}
                    type="button"
                    onClick={() => setInput(example)}
                    className={`w-full text-left px-4 py-2 rounded-lg bg-slate-800/30 hover:bg-slate-800/50 border border-slate-700/30 hover:border-purple-500/30 transition-all text-sm text-slate-300 ${
                      idx === exampleIndex % 4 ? 'animate-pulse border-purple-500/50' : ''
                    }`}
                  >
                    {example}
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Submit Button */}
          <button
            type="submit"
            disabled={!input.trim()}
            className="w-full py-4 rounded-xl bg-gradient-to-r from-purple-600 to-blue-600 hover:from-purple-500 hover:to-blue-500 disabled:from-slate-700 disabled:to-slate-700 disabled:cursor-not-allowed text-white font-semibold transition-all duration-300 hover:scale-[1.02] disabled:scale-100 shadow-lg shadow-purple-500/20"
          >
            {input.trim() ? '🚀 Execute Command' : '💭 Start typing...'}
          </button>
        </form>

        {/* Footer */}
        <div className="flex items-center justify-between pt-4 border-t border-slate-700/50">
          <div className="flex gap-2 text-xs text-slate-500">
            <kbd className="px-2 py-1 bg-slate-800 rounded border border-slate-700">Esc</kbd>
            <span>to close</span>
            <span className="mx-2">•</span>
            <kbd className="px-2 py-1 bg-slate-800 rounded border border-slate-700">Ctrl+K</kbd>
            <span>to reopen</span>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="text-xs text-slate-500 hover:text-white transition-colors"
          >
            Skip for now
          </button>
        </div>
      </DialogContent>
    </Dialog>
  );
};

export default CommandBox;