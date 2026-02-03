import React, { useState, useEffect, useRef } from 'react';
import { 
  Users, UserPlus, Link2, Copy, Check, X, 
  Maximize2, Minimize2, MonitorPlay, Gamepad2,
  ChevronUp, ChevronDown, ChevronLeft, ChevronRight,
  Video, VideoOff, Mic, MicOff, MessageSquare,
  Crown, Shield, Eye, Pencil, Loader2
} from 'lucide-react';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Badge } from './ui/badge';
import { Avatar, AvatarFallback } from './ui/avatar';
import { Card, CardContent } from './ui/card';
import { Dialog, DialogContent, DialogHeader, DialogTitle } from './ui/dialog';
import { ScrollArea } from './ui/scroll-area';
import { toast } from 'sonner';

// Simulated collaborators for demo
const DEMO_COLLABORATORS = [
  { id: '1', name: 'Player 1', color: '#ef4444', isHost: true, cursor: { line: 15, col: 8 } },
  { id: '2', name: 'Player 2', color: '#3b82f6', cursor: { line: 42, col: 12 } },
  { id: '3', name: 'Player 3', color: '#22c55e', cursor: { line: 28, col: 4 } },
  { id: '4', name: 'Player 4', color: '#f59e0b', cursor: { line: 7, col: 20 } }
];

// Split screen layouts
const SPLIT_LAYOUTS = {
  single: { name: 'Single', icon: MonitorPlay, grid: '1x1', players: 1 },
  vertical2: { name: '2P Vertical', icon: ChevronLeft, grid: '2x1', players: 2 },
  horizontal2: { name: '2P Horizontal', icon: ChevronUp, grid: '1x2', players: 2 },
  quad: { name: '4P Quad', icon: Gamepad2, grid: '2x2', players: 4 }
};

const SplitScreenCollab = ({ 
  isOpen, 
  onClose, 
  projectId, 
  currentUser,
  onLayoutChange 
}) => {
  const [sessionCode, setSessionCode] = useState('');
  const [joinCode, setJoinCode] = useState('');
  const [isHost, setIsHost] = useState(false);
  const [collaborators, setCollaborators] = useState([]);
  const [selectedLayout, setSelectedLayout] = useState('single');
  const [isConnecting, setIsConnecting] = useState(false);
  const [isCopied, setIsCopied] = useState(false);
  const [chatMessages, setChatMessages] = useState([]);
  const [chatInput, setChatInput] = useState('');
  const [showChat, setShowChat] = useState(false);

  // Generate a session code
  const generateSessionCode = () => {
    const chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789';
    let code = '';
    for (let i = 0; i < 6; i++) {
      code += chars.charAt(Math.floor(Math.random() * chars.length));
    }
    return code;
  };

  // Create a new session
  const createSession = async () => {
    setIsConnecting(true);
    
    // Simulate connection delay
    await new Promise(resolve => setTimeout(resolve, 1000));
    
    const code = generateSessionCode();
    setSessionCode(code);
    setIsHost(true);
    setCollaborators([{
      id: currentUser?.id || '1',
      name: currentUser?.username || 'Host',
      color: '#8b5cf6',
      isHost: true,
      status: 'active'
    }]);
    
    setIsConnecting(false);
    toast.success(`Session created! Code: ${code}`);
  };

  // Join existing session
  const joinSession = async () => {
    if (!joinCode.trim() || joinCode.length !== 6) {
      toast.error('Please enter a valid 6-character code');
      return;
    }

    setIsConnecting(true);
    
    // Simulate connection
    await new Promise(resolve => setTimeout(resolve, 1500));
    
    setSessionCode(joinCode.toUpperCase());
    setIsHost(false);
    
    // Add demo collaborators for testing
    setCollaborators([
      { id: '0', name: 'Host', color: '#8b5cf6', isHost: true, status: 'active' },
      { 
        id: currentUser?.id || 'me', 
        name: currentUser?.username || 'You', 
        color: '#22c55e', 
        isHost: false,
        status: 'active'
      }
    ]);
    
    setIsConnecting(false);
    toast.success('Joined session!');
  };

  // Copy session code
  const copyCode = () => {
    navigator.clipboard.writeText(sessionCode);
    setIsCopied(true);
    setTimeout(() => setIsCopied(false), 2000);
    toast.success('Code copied!');
  };

  // Leave session
  const leaveSession = () => {
    setSessionCode('');
    setJoinCode('');
    setIsHost(false);
    setCollaborators([]);
    toast.info('Left session');
  };

  // Send chat message
  const sendMessage = () => {
    if (!chatInput.trim()) return;
    
    setChatMessages(prev => [...prev, {
      id: Date.now(),
      user: currentUser?.username || 'You',
      message: chatInput,
      time: new Date().toLocaleTimeString()
    }]);
    setChatInput('');
  };

  // Render collaborator avatar with cursor indicator
  const CollaboratorBadge = ({ collab }) => (
    <div className="flex items-center gap-2 px-3 py-2 rounded-lg bg-slate-800/50 border border-slate-700">
      <div 
        className="w-3 h-3 rounded-full animate-pulse"
        style={{ backgroundColor: collab.color }}
      />
      <span className="text-sm text-white">{collab.name}</span>
      {collab.isHost && (
        <Crown className="h-3 w-3 text-yellow-400" />
      )}
      <span className="text-xs text-slate-500">
        L{collab.cursor?.line || 1}
      </span>
    </div>
  );

  // Render split screen preview
  const SplitPreview = ({ layout }) => {
    const config = SPLIT_LAYOUTS[layout];
    const [rows, cols] = config.grid.split('x').map(Number);
    
    return (
      <div 
        className="w-full aspect-video rounded-lg overflow-hidden border-2 border-slate-600"
        style={{
          display: 'grid',
          gridTemplateColumns: `repeat(${cols}, 1fr)`,
          gridTemplateRows: `repeat(${rows}, 1fr)`,
          gap: '2px',
          backgroundColor: '#1e1e1e'
        }}
      >
        {Array.from({ length: config.players }).map((_, i) => (
          <div 
            key={i}
            className="bg-slate-800 flex items-center justify-center"
            style={{
              borderLeft: i % cols !== 0 ? '2px solid #8b5cf6' : 'none',
              borderTop: i >= cols ? '2px solid #8b5cf6' : 'none'
            }}
          >
            <span className="text-xs text-slate-400">P{i + 1}</span>
          </div>
        ))}
      </div>
    );
  };

  return (
    <Dialog open={isOpen} onOpenChange={onClose}>
      <DialogContent className="max-w-2xl bg-slate-950 border-slate-800 p-0 overflow-hidden">
        <DialogHeader className="px-6 py-4 border-b border-slate-800 bg-gradient-to-r from-purple-900/50 to-pink-900/50">
          <DialogTitle className="flex items-center gap-3 text-white">
            <div className="p-2 rounded-lg bg-gradient-to-br from-red-500 via-blue-500 to-green-500">
              <Gamepad2 className="h-5 w-5 text-white" />
            </div>
            <div>
              <span className="text-xl font-bold">N64 Split Screen</span>
              <p className="text-sm text-slate-400 font-normal">Multiplayer Code Session</p>
            </div>
          </DialogTitle>
        </DialogHeader>

        <div className="p-6">
          {/* Not connected state */}
          {!sessionCode && (
            <div className="space-y-6">
              <div className="text-center py-4">
                <div className="w-20 h-20 mx-auto mb-4 rounded-full bg-gradient-to-br from-red-500 via-blue-500 to-green-500 flex items-center justify-center">
                  <Users className="h-10 w-10 text-white" />
                </div>
                <h3 className="text-xl font-bold text-white mb-2">Code Together</h3>
                <p className="text-slate-400 text-sm max-w-md mx-auto">
                  Start a multiplayer session and code with up to 4 players, N64 style!
                </p>
              </div>

              <div className="grid grid-cols-2 gap-4">
                {/* Create Session */}
                <Card className="bg-slate-900 border-slate-700">
                  <CardContent className="p-4 space-y-4">
                    <div className="flex items-center gap-2 text-purple-400">
                      <Crown className="h-5 w-5" />
                      <span className="font-semibold">Host Session</span>
                    </div>
                    <p className="text-sm text-slate-400">
                      Create a new session and invite friends to join your code.
                    </p>
                    <Button 
                      onClick={createSession}
                      disabled={isConnecting}
                      className="w-full bg-purple-600 hover:bg-purple-700"
                    >
                      {isConnecting ? (
                        <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                      ) : (
                        <UserPlus className="h-4 w-4 mr-2" />
                      )}
                      Create Session
                    </Button>
                  </CardContent>
                </Card>

                {/* Join Session */}
                <Card className="bg-slate-900 border-slate-700">
                  <CardContent className="p-4 space-y-4">
                    <div className="flex items-center gap-2 text-blue-400">
                      <Link2 className="h-5 w-5" />
                      <span className="font-semibold">Join Session</span>
                    </div>
                    <Input
                      value={joinCode}
                      onChange={(e) => setJoinCode(e.target.value.toUpperCase())}
                      placeholder="Enter 6-digit code"
                      maxLength={6}
                      className="bg-slate-800 border-slate-700 text-white text-center tracking-widest font-mono"
                    />
                    <Button 
                      onClick={joinSession}
                      disabled={isConnecting || joinCode.length !== 6}
                      className="w-full bg-blue-600 hover:bg-blue-700"
                    >
                      {isConnecting ? (
                        <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                      ) : (
                        <Users className="h-4 w-4 mr-2" />
                      )}
                      Join Session
                    </Button>
                  </CardContent>
                </Card>
              </div>
            </div>
          )}

          {/* Connected state */}
          {sessionCode && (
            <div className="space-y-6">
              {/* Session Info */}
              <div className="flex items-center justify-between p-4 rounded-lg bg-gradient-to-r from-purple-900/30 to-blue-900/30 border border-purple-500/30">
                <div>
                  <p className="text-xs text-slate-400 mb-1">Session Code</p>
                  <div className="flex items-center gap-2">
                    <span className="text-2xl font-mono font-bold text-white tracking-widest">
                      {sessionCode}
                    </span>
                    <Button
                      size="sm"
                      variant="ghost"
                      onClick={copyCode}
                      className="text-slate-400 hover:text-white"
                    >
                      {isCopied ? (
                        <Check className="h-4 w-4 text-green-400" />
                      ) : (
                        <Copy className="h-4 w-4" />
                      )}
                    </Button>
                  </div>
                </div>
                <div className="text-right">
                  <Badge className={isHost ? 'bg-yellow-600' : 'bg-blue-600'}>
                    {isHost ? 'Host' : 'Guest'}
                  </Badge>
                  <p className="text-xs text-slate-400 mt-1">
                    {collaborators.length} player{collaborators.length !== 1 ? 's' : ''} connected
                  </p>
                </div>
              </div>

              {/* Collaborators */}
              <div>
                <h4 className="text-sm font-semibold text-slate-400 mb-3">Players</h4>
                <div className="flex flex-wrap gap-2">
                  {collaborators.map(collab => (
                    <CollaboratorBadge key={collab.id} collab={collab} />
                  ))}
                </div>
              </div>

              {/* Split Screen Layout */}
              <div>
                <h4 className="text-sm font-semibold text-slate-400 mb-3">Screen Layout</h4>
                <div className="grid grid-cols-4 gap-2">
                  {Object.entries(SPLIT_LAYOUTS).map(([key, layout]) => (
                    <button
                      key={key}
                      onClick={() => {
                        setSelectedLayout(key);
                        if (onLayoutChange) onLayoutChange(key);
                      }}
                      className={`p-3 rounded-lg border-2 transition-all ${
                        selectedLayout === key
                          ? 'border-purple-500 bg-purple-500/20'
                          : 'border-slate-700 hover:border-slate-600 bg-slate-900'
                      }`}
                    >
                      <layout.icon className={`h-5 w-5 mx-auto mb-1 ${
                        selectedLayout === key ? 'text-purple-400' : 'text-slate-400'
                      }`} />
                      <p className="text-xs text-slate-300">{layout.name}</p>
                    </button>
                  ))}
                </div>
                
                {/* Layout Preview */}
                <div className="mt-4">
                  <SplitPreview layout={selectedLayout} />
                </div>
              </div>

              {/* Quick Chat */}
              <div className="border-t border-slate-800 pt-4">
                <button
                  onClick={() => setShowChat(!showChat)}
                  className="flex items-center gap-2 text-slate-400 hover:text-white mb-2"
                >
                  <MessageSquare className="h-4 w-4" />
                  <span className="text-sm">Quick Chat</span>
                  {showChat ? <ChevronUp className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />}
                </button>
                
                {showChat && (
                  <div className="space-y-2">
                    <ScrollArea className="h-32 rounded-lg bg-slate-900 p-2">
                      {chatMessages.length === 0 ? (
                        <p className="text-xs text-slate-500 text-center py-4">No messages yet</p>
                      ) : (
                        chatMessages.map(msg => (
                          <div key={msg.id} className="text-sm mb-1">
                            <span className="text-purple-400">{msg.user}:</span>
                            <span className="text-slate-300 ml-2">{msg.message}</span>
                          </div>
                        ))
                      )}
                    </ScrollArea>
                    <div className="flex gap-2">
                      <Input
                        value={chatInput}
                        onChange={(e) => setChatInput(e.target.value)}
                        onKeyDown={(e) => e.key === 'Enter' && sendMessage()}
                        placeholder="Type a message..."
                        className="flex-1 h-8 bg-slate-800 border-slate-700 text-white text-sm"
                      />
                      <Button size="sm" onClick={sendMessage} className="h-8">
                        Send
                      </Button>
                    </div>
                  </div>
                )}
              </div>

              {/* Leave Button */}
              <Button
                variant="outline"
                onClick={leaveSession}
                className="w-full border-red-500/50 text-red-400 hover:bg-red-500/20"
              >
                <X className="h-4 w-4 mr-2" />
                Leave Session
              </Button>
            </div>
          )}
        </div>
      </DialogContent>
    </Dialog>
  );
};

export default SplitScreenCollab;
