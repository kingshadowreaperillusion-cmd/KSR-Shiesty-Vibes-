import React, { useState, useEffect, useRef, useCallback } from 'react';
import { 
  Users, UserPlus, Link2, Copy, Check, X, 
  Maximize2, Minimize2, MonitorPlay, Gamepad2,
  ChevronUp, ChevronDown, ChevronLeft, ChevronRight,
  Video, VideoOff, Mic, MicOff, MessageSquare,
  Crown, Shield, Eye, Pencil, Loader2, Wifi, WifiOff, Send
} from 'lucide-react';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Badge } from './ui/badge';
import { Avatar, AvatarFallback } from './ui/avatar';
import { Card, CardContent } from './ui/card';
import { Dialog, DialogContent, DialogHeader, DialogTitle } from './ui/dialog';
import { ScrollArea } from './ui/scroll-area';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './ui/tabs';
import { toast } from 'sonner';
import { api } from '../services/api';

// Split screen layouts - N64 style
const LAYOUTS = {
  single: { name: 'Single View', icon: MonitorPlay, grid: 'grid-cols-1', maxPlayers: 4, description: 'One shared view' },
  split_2: { name: '2-Player Split', icon: ChevronLeft, grid: 'grid-cols-2', maxPlayers: 2, description: 'Side by side' },
  split_4: { name: '4-Player Quad', icon: Gamepad2, grid: 'grid-cols-2 grid-rows-2', maxPlayers: 4, description: 'N64 style!' },
  focus: { name: 'Focus Mode', icon: Eye, grid: 'grid-cols-1', maxPlayers: 4, description: 'One driver, others watch' }
};

// Player colors
const PLAYER_COLORS = ['#ef4444', '#3b82f6', '#22c55e', '#f59e0b'];

const SplitScreenCollab = ({ 
  isOpen, 
  onClose, 
  projectId, 
  currentUser,
  currentCode,
  onLayoutChange,
  onCodeSync,
  onCursorUpdate
}) => {
  // Connection state
  const [isConnected, setIsConnected] = useState(false);
  const [isConnecting, setIsConnecting] = useState(false);
  const [sessionId, setSessionId] = useState(null);
  const [sessionCode, setSessionCode] = useState('');
  const [joinCode, setJoinCode] = useState('');
  const [isHost, setIsHost] = useState(false);
  
  // Session state
  const [collaborators, setCollaborators] = useState([]);
  const [selectedLayout, setSelectedLayout] = useState('single');
  const [cursors, setCursors] = useState({});
  
  // Chat state
  const [chatMessages, setChatMessages] = useState([]);
  const [chatInput, setChatInput] = useState('');
  const [showChat, setShowChat] = useState(false);
  const [unreadCount, setUnreadCount] = useState(0);
  
  // UI state
  const [isCopied, setIsCopied] = useState(false);
  const [activeTab, setActiveTab] = useState('connect');
  
  // Refs
  const wsRef = useRef(null);
  const chatEndRef = useRef(null);
  const reconnectTimeoutRef = useRef(null);

  // Get WebSocket URL
  const getWsUrl = useCallback(() => {
    const backendUrl = process.env.REACT_APP_BACKEND_URL || '';
    const wsProtocol = backendUrl.startsWith('https') ? 'wss' : 'ws';
    const host = backendUrl.replace(/^https?:\/\//, '');
    return `${wsProtocol}://${host}/api/collab/ws`;
  }, []);

  // Auto-scroll chat
  useEffect(() => {
    if (showChat) {
      chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
      setUnreadCount(0);
    }
  }, [chatMessages, showChat]);

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      if (wsRef.current) {
        wsRef.current.close();
      }
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
      }
    };
  }, []);

  // Connect to WebSocket
  const connectWebSocket = useCallback((sid) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      return;
    }

    const wsUrl = `${getWsUrl()}/${sid}`;
    console.log('Connecting to WebSocket:', wsUrl);
    
    const ws = new WebSocket(wsUrl);
    wsRef.current = ws;

    ws.onopen = () => {
      console.log('WebSocket connected, sending auth with JWT...');
      // Get JWT token from localStorage
      const token = localStorage.getItem('token');
      
      if (!token) {
        console.error('No auth token found');
        toast.error('Authentication required');
        ws.close();
        return;
      }
      
      // Send authentication with JWT token
      ws.send(JSON.stringify({
        type: 'auth',
        token: token,
        color: PLAYER_COLORS[0]
      }));
    };

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        handleWebSocketMessage(data);
      } catch (e) {
        console.error('Failed to parse WebSocket message:', e);
      }
    };

    ws.onerror = (error) => {
      console.error('WebSocket error:', error);
      toast.error('Connection error');
    };

    ws.onclose = (event) => {
      console.log('WebSocket closed:', event.code, event.reason);
      setIsConnected(false);
      
      // Attempt reconnect if not intentional close
      if (event.code !== 1000 && sessionId) {
        reconnectTimeoutRef.current = setTimeout(() => {
          toast.info('Reconnecting...');
          connectWebSocket(sessionId);
        }, 3000);
      }
    };
  }, [currentUser, getWsUrl, sessionId]);

  // Handle incoming WebSocket messages
  const handleWebSocketMessage = useCallback((data) => {
    console.log('WS message:', data.type, data);
    
    switch (data.type) {
      case 'connected':
        setIsConnected(true);
        setIsHost(data.is_host);
        setCollaborators(data.participants || []);
        setCursors(data.cursors || {});
        setChatMessages(data.chat_history || []);
        if (data.layout) setSelectedLayout(data.layout);
        toast.success('Connected to collaboration session!');
        setActiveTab('session');
        break;
        
      case 'user_joined':
        setCollaborators(data.participants || []);
        toast.success(`${data.user?.username || 'Someone'} joined the session`);
        break;
        
      case 'user_left':
        setCollaborators(data.participants || []);
        toast.info(`${data.username || 'Someone'} left the session`);
        break;
        
      case 'cursor_update':
        setCursors(prev => ({
          ...prev,
          [data.user_id]: data.cursor
        }));
        if (onCursorUpdate) {
          onCursorUpdate(data.user_id, data.cursor);
        }
        break;
        
      case 'code_sync':
        if (onCodeSync) {
          onCodeSync(data.file, data.content, data.user_id);
        }
        break;
        
      case 'chat_message':
        setChatMessages(prev => [...prev, data]);
        if (!showChat) {
          setUnreadCount(prev => prev + 1);
        }
        break;
        
      case 'layout_updated':
        setSelectedLayout(data.layout);
        if (onLayoutChange) {
          onLayoutChange(data.layout);
        }
        toast.info(`Layout changed to ${LAYOUTS[data.layout]?.name || data.layout}`);
        break;
        
      case 'session_closed':
        toast.info('Session has been closed');
        handleDisconnect();
        break;
        
      case 'error':
        toast.error(data.message || 'An error occurred');
        break;
        
      default:
        console.log('Unknown message type:', data.type);
    }
  }, [onCodeSync, onCursorUpdate, onLayoutChange, showChat]);

  // Create a new session
  const createSession = async () => {
    if (!projectId) {
      toast.error('No project selected');
      return;
    }
    
    setIsConnecting(true);
    try {
      const response = await api.post('/api/collab/session/create', {
        project_id: projectId
      });
      
      if (response.data.success) {
        const { session_id, code } = response.data;
        setSessionId(session_id);
        setSessionCode(code);
        setIsHost(true);
        
        // Connect to WebSocket
        connectWebSocket(session_id);
        
        toast.success(`Session created! Code: ${code}`);
      }
    } catch (error) {
      console.error('Failed to create session:', error);
      toast.error(error.response?.data?.detail || 'Failed to create session');
    } finally {
      setIsConnecting(false);
    }
  };

  // Join an existing session
  const joinSession = async () => {
    if (!joinCode.trim() || joinCode.length !== 6) {
      toast.error('Enter a valid 6-character code');
      return;
    }
    
    setIsConnecting(true);
    try {
      const response = await api.post('/api/collab/session/join', {
        code: joinCode.toUpperCase()
      });
      
      if (response.data.success) {
        const { session_id, host_id } = response.data;
        setSessionId(session_id);
        setSessionCode(joinCode.toUpperCase());
        setIsHost(host_id === currentUser?.id);
        
        // Connect to WebSocket
        connectWebSocket(session_id);
      }
    } catch (error) {
      console.error('Failed to join session:', error);
      toast.error(error.response?.data?.detail || 'Failed to join session');
    } finally {
      setIsConnecting(false);
    }
  };

  // Disconnect from session
  const handleDisconnect = useCallback(() => {
    if (wsRef.current) {
      wsRef.current.close(1000, 'User left');
    }
    setIsConnected(false);
    setSessionId(null);
    setSessionCode('');
    setCollaborators([]);
    setChatMessages([]);
    setCursors({});
    setIsHost(false);
    setActiveTab('connect');
  }, []);

  // Send chat message
  const sendChatMessage = () => {
    if (!chatInput.trim() || !wsRef.current || wsRef.current.readyState !== WebSocket.OPEN) {
      return;
    }
    
    wsRef.current.send(JSON.stringify({
      type: 'chat',
      message: chatInput.trim()
    }));
    setChatInput('');
  };

  // Send cursor position
  const sendCursorPosition = useCallback((line, column, file) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({
        type: 'cursor_move',
        line,
        column,
        file
      }));
    }
  }, []);

  // Send code change
  const sendCodeChange = useCallback((file, content, change) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({
        type: 'code_change',
        file,
        content,
        change
      }));
    }
  }, []);

  // Change layout (host only)
  const changeLayout = (layout) => {
    if (!isHost) {
      toast.error('Only the host can change the layout');
      return;
    }
    
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({
        type: 'layout_change',
        layout
      }));
    }
    setSelectedLayout(layout);
  };

  // Copy session code
  const copySessionCode = () => {
    navigator.clipboard.writeText(sessionCode);
    setIsCopied(true);
    toast.success('Code copied!');
    setTimeout(() => setIsCopied(false), 2000);
  };

  // Expose methods for parent component
  React.useImperativeHandle(React.useRef(), () => ({
    sendCursorPosition,
    sendCodeChange,
    isConnected
  }));

  return (
    <Dialog open={isOpen} onOpenChange={(open) => !open && onClose()}>
      <DialogContent className="bg-slate-900 border-slate-700 text-white max-w-2xl">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2">
            <Gamepad2 className="h-5 w-5 text-green-400" />
            Live Collaboration
            {isConnected && (
              <Badge className="bg-green-500/20 text-green-400 ml-2">
                <Wifi className="h-3 w-3 mr-1" />
                Connected
              </Badge>
            )}
          </DialogTitle>
        </DialogHeader>

        <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
          <TabsList className="grid w-full grid-cols-3 bg-slate-800">
            <TabsTrigger value="connect" className="data-[state=active]:bg-slate-700">
              {isConnected ? 'Session' : 'Connect'}
            </TabsTrigger>
            <TabsTrigger value="session" disabled={!isConnected} className="data-[state=active]:bg-slate-700">
              Players ({collaborators.length}/4)
            </TabsTrigger>
            <TabsTrigger value="chat" disabled={!isConnected} className="data-[state=active]:bg-slate-700 relative">
              Chat
              {unreadCount > 0 && (
                <span className="absolute -top-1 -right-1 bg-red-500 text-white text-xs rounded-full h-4 w-4 flex items-center justify-center">
                  {unreadCount}
                </span>
              )}
            </TabsTrigger>
          </TabsList>

          {/* Connect Tab */}
          <TabsContent value="connect" className="space-y-4 mt-4">
            {!isConnected ? (
              <>
                {/* Create Session */}
                <Card className="bg-slate-800 border-slate-700">
                  <CardContent className="p-4">
                    <h3 className="text-white font-semibold mb-3 flex items-center gap-2">
                      <Crown className="h-4 w-4 text-yellow-400" />
                      Host a Session
                    </h3>
                    <p className="text-slate-400 text-sm mb-4">
                      Create a room and invite up to 3 friends to code together.
                    </p>
                    <Button
                      onClick={createSession}
                      disabled={isConnecting || !projectId}
                      className="w-full bg-gradient-to-r from-green-600 to-emerald-600 hover:from-green-700 hover:to-emerald-700"
                    >
                      {isConnecting ? (
                        <Loader2 className="h-4 w-4 animate-spin mr-2" />
                      ) : (
                        <Users className="h-4 w-4 mr-2" />
                      )}
                      Create Session
                    </Button>
                  </CardContent>
                </Card>

                {/* Join Session */}
                <Card className="bg-slate-800 border-slate-700">
                  <CardContent className="p-4">
                    <h3 className="text-white font-semibold mb-3 flex items-center gap-2">
                      <UserPlus className="h-4 w-4 text-blue-400" />
                      Join a Session
                    </h3>
                    <p className="text-slate-400 text-sm mb-4">
                      Enter the 6-character code shared by the host.
                    </p>
                    <div className="flex gap-2">
                      <Input
                        value={joinCode}
                        onChange={(e) => setJoinCode(e.target.value.toUpperCase().slice(0, 6))}
                        placeholder="ABC123"
                        className="bg-slate-900 border-slate-600 text-white text-center font-mono text-lg tracking-wider"
                        maxLength={6}
                      />
                      <Button
                        onClick={joinSession}
                        disabled={isConnecting || joinCode.length !== 6}
                        className="bg-blue-600 hover:bg-blue-700"
                      >
                        {isConnecting ? (
                          <Loader2 className="h-4 w-4 animate-spin" />
                        ) : (
                          'Join'
                        )}
                      </Button>
                    </div>
                  </CardContent>
                </Card>
              </>
            ) : (
              /* Connected Session Info */
              <Card className="bg-slate-800 border-slate-700">
                <CardContent className="p-4 space-y-4">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-slate-400 text-sm">Session Code</p>
                      <p className="text-2xl font-mono font-bold text-white tracking-wider">{sessionCode}</p>
                    </div>
                    <Button
                      variant="outline"
                      onClick={copySessionCode}
                      className="border-slate-600"
                    >
                      {isCopied ? <Check className="h-4 w-4" /> : <Copy className="h-4 w-4" />}
                    </Button>
                  </div>
                  
                  {isHost && (
                    <Badge className="bg-yellow-500/20 text-yellow-400">
                      <Crown className="h-3 w-3 mr-1" />
                      You are the host
                    </Badge>
                  )}
                  
                  <Button
                    variant="destructive"
                    onClick={handleDisconnect}
                    className="w-full"
                  >
                    <WifiOff className="h-4 w-4 mr-2" />
                    {isHost ? 'End Session' : 'Leave Session'}
                  </Button>
                </CardContent>
              </Card>
            )}
          </TabsContent>

          {/* Session/Players Tab */}
          <TabsContent value="session" className="space-y-4 mt-4">
            {/* Layout Selection */}
            <div>
              <h3 className="text-white font-semibold mb-3">Screen Layout</h3>
              <div className="grid grid-cols-2 gap-2">
                {Object.entries(LAYOUTS).map(([key, layout]) => {
                  const Icon = layout.icon;
                  return (
                    <Button
                      key={key}
                      variant={selectedLayout === key ? 'default' : 'outline'}
                      onClick={() => changeLayout(key)}
                      disabled={!isHost}
                      className={`flex flex-col items-center p-3 h-auto ${
                        selectedLayout === key 
                          ? 'bg-green-600 hover:bg-green-700' 
                          : 'border-slate-600 hover:bg-slate-800'
                      }`}
                    >
                      <Icon className="h-5 w-5 mb-1" />
                      <span className="text-xs">{layout.name}</span>
                    </Button>
                  );
                })}
              </div>
              {!isHost && (
                <p className="text-slate-500 text-xs mt-2">Only the host can change the layout</p>
              )}
            </div>

            {/* Participants */}
            <div>
              <h3 className="text-white font-semibold mb-3">Players ({collaborators.length}/4)</h3>
              <div className="space-y-2">
                {collaborators.map((player, index) => (
                  <div
                    key={player.id}
                    className="flex items-center gap-3 p-3 bg-slate-800 rounded-lg"
                    style={{ borderLeft: `4px solid ${player.color || PLAYER_COLORS[index]}` }}
                  >
                    <Avatar className="h-8 w-8">
                      <AvatarFallback style={{ backgroundColor: player.color || PLAYER_COLORS[index] }}>
                        {player.username?.charAt(0).toUpperCase() || 'P'}
                      </AvatarFallback>
                    </Avatar>
                    <div className="flex-1">
                      <p className="text-white font-medium flex items-center gap-2">
                        {player.username || `Player ${index + 1}`}
                        {player.is_host && <Crown className="h-3 w-3 text-yellow-400" />}
                        {player.id === currentUser?.id && (
                          <Badge variant="outline" className="text-xs">You</Badge>
                        )}
                      </p>
                      {player.cursor?.file && (
                        <p className="text-slate-500 text-xs">
                          Editing: {player.cursor.file} (L{player.cursor.line})
                        </p>
                      )}
                    </div>
                    <div className="w-3 h-3 rounded-full bg-green-500 animate-pulse" title="Online" />
                  </div>
                ))}
                
                {collaborators.length < 4 && (
                  <div className="flex items-center gap-3 p-3 bg-slate-800/50 rounded-lg border-2 border-dashed border-slate-700">
                    <div className="h-8 w-8 rounded-full bg-slate-700 flex items-center justify-center">
                      <UserPlus className="h-4 w-4 text-slate-500" />
                    </div>
                    <p className="text-slate-500">Waiting for players...</p>
                  </div>
                )}
              </div>
            </div>
          </TabsContent>

          {/* Chat Tab */}
          <TabsContent value="chat" className="mt-4">
            <div className="flex flex-col h-80">
              <ScrollArea className="flex-1 pr-4">
                <div className="space-y-3">
                  {chatMessages.length === 0 ? (
                    <p className="text-slate-500 text-center py-8">No messages yet. Start chatting!</p>
                  ) : (
                    chatMessages.map((msg, i) => {
                      const isMe = msg.user_id === currentUser?.id;
                      const player = collaborators.find(c => c.id === msg.user_id);
                      return (
                        <div
                          key={msg.id || i}
                          className={`flex ${isMe ? 'justify-end' : 'justify-start'}`}
                        >
                          <div
                            className={`max-w-[80%] rounded-lg px-3 py-2 ${
                              isMe ? 'bg-blue-600' : 'bg-slate-800'
                            }`}
                          >
                            {!isMe && (
                              <p className="text-xs font-semibold mb-1" style={{ color: player?.color || '#fff' }}>
                                {msg.username}
                              </p>
                            )}
                            <p className="text-white text-sm">{msg.message}</p>
                            <p className="text-xs text-slate-400 mt-1">
                              {new Date(msg.timestamp).toLocaleTimeString()}
                            </p>
                          </div>
                        </div>
                      );
                    })
                  )}
                  <div ref={chatEndRef} />
                </div>
              </ScrollArea>
              
              <div className="flex gap-2 mt-4">
                <Input
                  value={chatInput}
                  onChange={(e) => setChatInput(e.target.value)}
                  placeholder="Type a message..."
                  className="flex-1 bg-slate-800 border-slate-600 text-white"
                  onKeyDown={(e) => e.key === 'Enter' && sendChatMessage()}
                />
                <Button onClick={sendChatMessage} disabled={!chatInput.trim()}>
                  <Send className="h-4 w-4" />
                </Button>
              </div>
            </div>
          </TabsContent>
        </Tabs>
      </DialogContent>
    </Dialog>
  );
};

export default SplitScreenCollab;
