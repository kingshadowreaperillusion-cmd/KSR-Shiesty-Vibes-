import React, { useState } from 'react';
import { Send, Sparkles, Settings } from 'lucide-react';
import { Button } from './ui/button';
import { Textarea } from './ui/textarea';
import { mockAIProviders, mockAIResponse } from '../mock';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './ui/select';
import { ScrollArea } from './ui/scroll-area';
import { toast } from 'sonner';

const AIAssistant = ({ code, language }) => {
  const [messages, setMessages] = useState(mockAIResponse);
  const [input, setInput] = useState('');
  const [selectedProvider, setSelectedProvider] = useState('openai');
  const [isLoading, setIsLoading] = useState(false);
  const [showSettings, setShowSettings] = useState(false);

  const handleSend = () => {
    if (!input.trim()) return;

    const userMessage = { role: 'user', content: input };
    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setIsLoading(true);

    // Simulate AI response
    setTimeout(() => {
      const aiMessage = {
        role: 'assistant',
        content: `This is a mock response from ${mockAIProviders.find(p => p.id === selectedProvider)?.name}. \n\nIn the full version, I will:\n- Analyze your code\n- Provide suggestions\n- Generate code snippets\n- Help debug issues\n\nAPI integration coming soon!`
      };
      setMessages(prev => [...prev, aiMessage]);
      setIsLoading(false);
    }, 1000);
  };

  const handleQuickAction = (action) => {
    let prompt = '';
    switch (action) {
      case 'explain':
        prompt = 'Explain this code to me';
        break;
      case 'optimize':
        prompt = 'How can I optimize this code?';
        break;
      case 'debug':
        prompt = 'Help me debug this code';
        break;
      case 'refactor':
        prompt = 'Suggest refactoring improvements';
        break;
      default:
        break;
    }
    setInput(prompt);
  };

  return (
    <div className="h-full flex flex-col bg-slate-900">
      {/* Header */}
      <div className="h-10 bg-slate-900 border-b border-slate-800 flex items-center justify-between px-4">
        <div className="flex items-center space-x-2">
          <Sparkles className="h-4 w-4 text-purple-400" />
          <span className="text-sm text-slate-300 font-medium">AI Assistant</span>
        </div>
        <Button
          variant="ghost"
          size="icon"
          className="h-6 w-6 hover:bg-slate-800"
          onClick={() => setShowSettings(!showSettings)}
        >
          <Settings className="h-3 w-3 text-slate-400" />
        </Button>
      </div>

      {/* Settings Panel */}
      {showSettings && (
        <div className="p-4 border-b border-slate-800 bg-slate-950">
          <div className="space-y-3">
            <div>
              <label className="text-xs text-slate-400 mb-2 block">AI Provider</label>
              <Select value={selectedProvider} onValueChange={setSelectedProvider}>
                <SelectTrigger className="bg-slate-900 border-slate-700 text-white">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent className="bg-slate-800 border-slate-700">
                  {mockAIProviders.map(provider => (
                    <SelectItem
                      key={provider.id}
                      value={provider.id}
                      className="text-white hover:bg-slate-700"
                    >
                      {provider.name}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
            <p className="text-xs text-slate-500">
              Configure API keys in Settings to enable AI features
            </p>
          </div>
        </div>
      )}

      {/* Quick Actions */}
      <div className="p-3 border-b border-slate-800 bg-slate-950">
        <div className="flex flex-wrap gap-2">
          <Button
            size="sm"
            variant="outline"
            className="text-xs border-slate-700 hover:bg-slate-800 text-slate-300"
            onClick={() => handleQuickAction('explain')}
          >
            Explain Code
          </Button>
          <Button
            size="sm"
            variant="outline"
            className="text-xs border-slate-700 hover:bg-slate-800 text-slate-300"
            onClick={() => handleQuickAction('optimize')}
          >
            Optimize
          </Button>
          <Button
            size="sm"
            variant="outline"
            className="text-xs border-slate-700 hover:bg-slate-800 text-slate-300"
            onClick={() => handleQuickAction('debug')}
          >
            Debug
          </Button>
          <Button
            size="sm"
            variant="outline"
            className="text-xs border-slate-700 hover:bg-slate-800 text-slate-300"
            onClick={() => handleQuickAction('refactor')}
          >
            Refactor
          </Button>
        </div>
      </div>

      {/* Chat Messages */}
      <ScrollArea className="flex-1 p-4">
        <div className="space-y-4">
          {messages.map((message, index) => (
            <div
              key={index}
              className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              <div
                className={`max-w-[85%] rounded-lg p-3 ${
                  message.role === 'user'
                    ? 'bg-blue-600 text-white'
                    : 'bg-slate-800 text-slate-200'
                }`}
              >
                <div className="text-xs mb-1 opacity-70">
                  {message.role === 'user' ? 'You' : mockAIProviders.find(p => p.id === selectedProvider)?.name}
                </div>
                <p className="text-sm whitespace-pre-wrap">{message.content}</p>
              </div>
            </div>
          ))}
          {isLoading && (
            <div className="flex justify-start">
              <div className="bg-slate-800 rounded-lg p-3">
                <div className="flex items-center space-x-2">
                  <div className="animate-bounce h-2 w-2 bg-purple-400 rounded-full" />
                  <div className="animate-bounce h-2 w-2 bg-purple-400 rounded-full" style={{ animationDelay: '0.1s' }} />
                  <div className="animate-bounce h-2 w-2 bg-purple-400 rounded-full" style={{ animationDelay: '0.2s' }} />
                </div>
              </div>
            </div>
          )}
        </div>
      </ScrollArea>

      {/* Input Area */}
      <div className="p-4 border-t border-slate-800 bg-slate-950">
        <div className="flex space-x-2">
          <Textarea
            placeholder="Ask AI about your code..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                handleSend();
              }
            }}
            className="bg-slate-900 border-slate-700 text-white resize-none"
            rows={3}
          />
          <Button
            onClick={handleSend}
            disabled={!input.trim() || isLoading}
            className="bg-purple-600 hover:bg-purple-700 text-white"
            size="icon"
          >
            <Send className="h-4 w-4" />
          </Button>
        </div>
      </div>
    </div>
  );
};

export default AIAssistant;