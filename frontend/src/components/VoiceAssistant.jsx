import React, { useState, useRef, useCallback, useEffect } from 'react';
import { 
  Mic, MicOff, Volume2, VolumeX, Sparkles, 
  Loader2, Shield, Palette, Wand2, MessageSquare,
  AlertTriangle, CheckCircle2, X
} from 'lucide-react';
import { Button } from './ui/button';
import { Card, CardContent } from './ui/card';
import { Badge } from './ui/badge';
import { ScrollArea } from './ui/scroll-area';
import { Dialog, DialogContent, DialogHeader, DialogTitle } from './ui/dialog';
import { toast } from 'sonner';
import { api } from '../services/api';

// Allowed modification types - ONLY cosmetic, never security/core
const ALLOWED_MODIFICATIONS = {
  theme: ['bg', 'surface', 'primary', 'secondary', 'accent', 'text', 'muted'],
  layout: ['fontSize', 'fontFamily', 'borderRadius', 'spacing'],
  effects: ['animations', 'transitions', 'shadows', 'blur']
};

// Explicitly blocked - these can NEVER be modified by voice
const BLOCKED_PATTERNS = [
  'auth', 'login', 'password', 'token', 'security', 'api', 'backend',
  'database', 'mongodb', 'delete', 'remove', 'drop', 'execute', 'eval',
  'script', 'injection', 'admin', 'sudo', 'root', 'credential'
];

const VoiceAssistant = ({ isOpen, onClose, onApplyChanges, currentTheme }) => {
  // Voice state
  const [isListening, setIsListening] = useState(false);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [voiceEnabled, setVoiceEnabled] = useState(true);
  const [transcript, setTranscript] = useState('');
  
  // Conversation state
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      content: "Hey! I'm your UI assistant. Tell me how you want to customize the look - colors, themes, fonts. I can only change cosmetic stuff, never security or core features. What's your vibe?",
      type: 'greeting'
    }
  ]);
  const [isProcessing, setIsProcessing] = useState(false);
  const [pendingChanges, setPendingChanges] = useState(null);
  
  // Refs
  const recognitionRef = useRef(null);
  const synthRef = useRef(window.speechSynthesis);
  const messagesEndRef = useRef(null);

  // Auto-scroll messages
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  // Initialize speech recognition
  useEffect(() => {
    if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
      recognitionRef.current = new SpeechRecognition();
      recognitionRef.current.continuous = false;
      recognitionRef.current.interimResults = true;
      recognitionRef.current.lang = 'en-US';

      recognitionRef.current.onresult = (event) => {
        const current = event.resultIndex;
        const result = event.results[current];
        const text = result[0].transcript;
        setTranscript(text);
        
        if (result.isFinal) {
          handleVoiceInput(text);
        }
      };

      recognitionRef.current.onerror = (event) => {
        console.error('Speech recognition error:', event.error);
        setIsListening(false);
        if (event.error !== 'no-speech') {
          toast.error('Voice recognition error. Try again.');
        }
      };

      recognitionRef.current.onend = () => {
        setIsListening(false);
      };
    }

    return () => {
      if (recognitionRef.current) {
        recognitionRef.current.stop();
      }
      synthRef.current?.cancel();
    };
  }, []);

  // Security check - ensure request is safe
  const isRequestSafe = useCallback((text) => {
    const lowerText = text.toLowerCase();
    
    for (const blocked of BLOCKED_PATTERNS) {
      if (lowerText.includes(blocked)) {
        return { safe: false, reason: `Request contains blocked term: "${blocked}"` };
      }
    }
    
    // Check for code injection attempts
    if (/<script|javascript:|eval\(|onclick|onerror/i.test(text)) {
      return { safe: false, reason: 'Potential code injection detected' };
    }
    
    return { safe: true };
  }, []);

  // Parse AI response for theme changes
  const parseThemeChanges = useCallback((response) => {
    try {
      // Look for JSON in the response
      const jsonMatch = response.match(/\{[\s\S]*?\}/);
      if (jsonMatch) {
        const changes = JSON.parse(jsonMatch[0]);
        
        // Validate changes are only for allowed properties
        const validChanges = {};
        for (const [key, value] of Object.entries(changes)) {
          if (ALLOWED_MODIFICATIONS.theme.includes(key)) {
            // Validate it's a valid hex color
            if (/^#[0-9A-Fa-f]{6}$/.test(value)) {
              validChanges[key] = value;
            }
          }
        }
        
        if (Object.keys(validChanges).length > 0) {
          return validChanges;
        }
      }
    } catch (e) {
      console.error('Failed to parse theme changes:', e);
    }
    return null;
  }, []);

  // Handle voice input
  const handleVoiceInput = useCallback(async (text) => {
    if (!text.trim()) return;
    
    // Security check first
    const securityCheck = isRequestSafe(text);
    if (!securityCheck.safe) {
      addMessage('user', text);
      addMessage('assistant', `🛡️ I can't do that - ${securityCheck.reason}. I'm only allowed to change colors, themes, and visual stuff. Try asking for a color change instead!`, 'security');
      speak("Sorry, I can't help with that. I'm only allowed to change visual things like colors and themes.");
      setTranscript('');
      return;
    }
    
    addMessage('user', text);
    setTranscript('');
    setIsProcessing(true);
    
    try {
      // Send to AI with strict instructions
      const response = await api.post('/api/ai/chat', {
        ai_type: 'dooski',
        message: `You are a UI customization assistant for an IDE. You can ONLY suggest color/theme changes.
        
RULES:
1. ONLY respond with color theme suggestions
2. NEVER discuss code, security, auth, databases, or backend
3. For ANY non-cosmetic request, politely decline
4. Output theme as JSON: {"bg": "#hex", "primary": "#hex", "secondary": "#hex", "accent": "#hex", "text": "#hex", "surface": "#hex", "muted": "#hex"}

Current theme: ${JSON.stringify(currentTheme)}

User request: "${text}"

Respond naturally, then provide the theme JSON if making changes.`
      });
      
      const aiResponse = response.data.response || response.data.message || '';
      
      // Parse any theme changes from response
      const themeChanges = parseThemeChanges(aiResponse);
      
      // Clean response for display (remove JSON)
      const displayResponse = aiResponse.replace(/\{[\s\S]*?\}/g, '').trim();
      
      if (themeChanges) {
        addMessage('assistant', displayResponse || "Here's your new look! Check out the preview.", 'suggestion');
        setPendingChanges(themeChanges);
        speak(displayResponse || "I've got some changes ready for you. Take a look at the preview!");
      } else {
        addMessage('assistant', displayResponse || "I understand! Let me know if you want to change any colors.", 'chat');
        speak(displayResponse || "Got it! Just let me know what colors you'd like.");
      }
      
    } catch (error) {
      console.error('AI error:', error);
      addMessage('assistant', "Oops, had trouble processing that. Try again?", 'error');
      speak("Sorry, I had trouble with that. Can you try again?");
    } finally {
      setIsProcessing(false);
    }
  }, [currentTheme, isRequestSafe, parseThemeChanges]);

  // Add message to conversation
  const addMessage = (role, content, type = 'chat') => {
    setMessages(prev => [...prev, {
      id: Date.now(),
      role,
      content,
      type,
      timestamp: new Date().toISOString()
    }]);
  };

  // Text-to-speech
  const speak = useCallback((text) => {
    if (!voiceEnabled || !synthRef.current) return;
    
    synthRef.current.cancel();
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.rate = 1.0;
    utterance.pitch = 1.0;
    utterance.volume = 0.8;
    
    // Try to use a good voice
    const voices = synthRef.current.getVoices();
    const preferredVoice = voices.find(v => 
      v.name.includes('Samantha') || 
      v.name.includes('Google') || 
      v.name.includes('Microsoft')
    );
    if (preferredVoice) {
      utterance.voice = preferredVoice;
    }
    
    utterance.onstart = () => setIsSpeaking(true);
    utterance.onend = () => setIsSpeaking(false);
    
    synthRef.current.speak(utterance);
  }, [voiceEnabled]);

  // Toggle listening
  const toggleListening = () => {
    if (!recognitionRef.current) {
      toast.error('Voice recognition not supported in this browser');
      return;
    }
    
    if (isListening) {
      recognitionRef.current.stop();
      setIsListening(false);
    } else {
      setTranscript('');
      recognitionRef.current.start();
      setIsListening(true);
    }
  };

  // Apply pending changes
  const applyChanges = () => {
    if (pendingChanges && onApplyChanges) {
      onApplyChanges(pendingChanges);
      addMessage('assistant', "✨ Changes applied! Looking good!", 'success');
      speak("Done! Your new theme is live.");
      setPendingChanges(null);
      toast.success('Theme updated!');
    }
  };

  // Reject pending changes
  const rejectChanges = () => {
    setPendingChanges(null);
    addMessage('assistant', "No problem, I've discarded those changes. What else would you like?", 'chat');
    speak("No worries, I've kept your current theme. What else can I help with?");
  };

  return (
    <Dialog open={isOpen} onOpenChange={(open) => !open && onClose()}>
      <DialogContent className="bg-slate-900 border-slate-700 text-white max-w-lg">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2">
            <Wand2 className="h-5 w-5 text-purple-400" />
            Voice UI Assistant
            <Badge className="bg-green-500/20 text-green-400 ml-2">
              <Shield className="h-3 w-3 mr-1" />
              Sandboxed
            </Badge>
          </DialogTitle>
        </DialogHeader>
        
        {/* Security Notice */}
        <div className="bg-slate-800/50 rounded-lg p-3 text-xs text-slate-400 flex items-start gap-2">
          <Shield className="h-4 w-4 text-green-400 flex-shrink-0 mt-0.5" />
          <span>
            This assistant can <strong className="text-green-400">only change colors and visual themes</strong>. 
            It cannot access code, security settings, or any core functionality.
          </span>
        </div>
        
        {/* Conversation */}
        <ScrollArea className="h-64 pr-4">
          <div className="space-y-3">
            {messages.map((msg) => (
              <div
                key={msg.id}
                className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
              >
                <div
                  className={`max-w-[85%] rounded-lg px-3 py-2 ${
                    msg.role === 'user' 
                      ? 'bg-blue-600' 
                      : msg.type === 'security'
                        ? 'bg-red-900/50 border border-red-700'
                        : msg.type === 'success'
                          ? 'bg-green-900/50 border border-green-700'
                          : 'bg-slate-800'
                  }`}
                >
                  {msg.type === 'security' && (
                    <div className="flex items-center gap-1 text-red-400 text-xs mb-1">
                      <AlertTriangle className="h-3 w-3" />
                      Security Block
                    </div>
                  )}
                  <p className="text-sm text-white">{msg.content}</p>
                </div>
              </div>
            ))}
            
            {isProcessing && (
              <div className="flex justify-start">
                <div className="bg-slate-800 rounded-lg px-3 py-2">
                  <Loader2 className="h-4 w-4 animate-spin text-purple-400" />
                </div>
              </div>
            )}
            
            <div ref={messagesEndRef} />
          </div>
        </ScrollArea>
        
        {/* Pending Changes Preview */}
        {pendingChanges && (
          <Card className="bg-slate-800 border-purple-500/50">
            <CardContent className="p-3">
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm font-medium text-white flex items-center gap-2">
                  <Palette className="h-4 w-4 text-purple-400" />
                  Preview Changes
                </span>
                <div className="flex gap-2">
                  <Button size="sm" variant="ghost" onClick={rejectChanges}>
                    <X className="h-4 w-4" />
                  </Button>
                  <Button size="sm" onClick={applyChanges} className="bg-green-600 hover:bg-green-700">
                    <CheckCircle2 className="h-4 w-4 mr-1" />
                    Apply
                  </Button>
                </div>
              </div>
              <div className="flex gap-2 flex-wrap">
                {Object.entries(pendingChanges).map(([key, color]) => (
                  <div
                    key={key}
                    className="flex items-center gap-1 bg-slate-900 rounded px-2 py-1"
                  >
                    <div
                      className="w-4 h-4 rounded"
                      style={{ backgroundColor: color }}
                    />
                    <span className="text-xs text-slate-400">{key}</span>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        )}
        
        {/* Voice Input */}
        <div className="flex items-center gap-3">
          {/* Transcript display */}
          <div className="flex-1 bg-slate-800 rounded-lg px-3 py-2 min-h-[40px]">
            {transcript ? (
              <p className="text-sm text-white">{transcript}</p>
            ) : (
              <p className="text-sm text-slate-500">
                {isListening ? 'Listening...' : 'Click the mic and speak'}
              </p>
            )}
          </div>
          
          {/* Voice toggle */}
          <Button
            variant="ghost"
            size="icon"
            onClick={() => setVoiceEnabled(!voiceEnabled)}
            className={voiceEnabled ? 'text-green-400' : 'text-slate-500'}
          >
            {voiceEnabled ? <Volume2 className="h-5 w-5" /> : <VolumeX className="h-5 w-5" />}
          </Button>
          
          {/* Mic button */}
          <Button
            onClick={toggleListening}
            disabled={isProcessing}
            className={`rounded-full w-12 h-12 ${
              isListening 
                ? 'bg-red-600 hover:bg-red-700 animate-pulse' 
                : 'bg-purple-600 hover:bg-purple-700'
            }`}
          >
            {isListening ? (
              <MicOff className="h-5 w-5" />
            ) : (
              <Mic className="h-5 w-5" />
            )}
          </Button>
        </div>
        
        {/* Quick suggestions */}
        <div className="flex gap-2 flex-wrap">
          {['Make it darker', 'Pink and black', 'Ocean vibes', 'Neon green'].map((suggestion) => (
            <Button
              key={suggestion}
              variant="outline"
              size="sm"
              onClick={() => handleVoiceInput(suggestion)}
              disabled={isProcessing}
              className="text-xs border-slate-700 hover:bg-slate-800"
            >
              {suggestion}
            </Button>
          ))}
        </div>
      </DialogContent>
    </Dialog>
  );
};

export default VoiceAssistant;
