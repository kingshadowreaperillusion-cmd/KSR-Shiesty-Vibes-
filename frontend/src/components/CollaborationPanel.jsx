import React, { useState, useEffect } from 'react';
import { 
  Users, Plus, Link, Copy, Check, X, Play, Pause, 
  FastForward, Zap, UserPlus, UserMinus, Settings,
  Monitor, Grid, LayoutGrid, Triangle
} from 'lucide-react';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from './ui/dialog';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './ui/select';
import { toast } from 'sonner';

const API_URL = process.env.REACT_APP_BACKEND_URL;

// Layout icons
const LAYOUT_ICONS = {
  single: <Monitor className="h-4 w-4" />,
  split2: <Grid className="h-4 w-4" />,
  split3: <Triangle className="h-4 w-4" />,
  split4: <LayoutGrid className="h-4 w-4" />
};

// Speed options with names
const SPEED_OPTIONS = [
  { value: 0.25, label: "0.25x", name: "Slow-mo" },
  { value: 0.5, label: "0.5x", name: "Careful" },
  { value: 1.0, label: "1x", name: "Normal" },
  { value: 2.0, label: "2x", name: "Fast" },
  { value: 4.0, label: "4x", name: "Turbo" },
  { value: 8.0, label: "8x", name: "🔥 SONIC.EXE 🔥" }
];

const CollaborationPanel = ({ projectId, onLayoutChange }) => {
  const [session, setSession] = useState(null);
  const [aiCollaborators, setAiCollaborators] = useState({});
  const [inviteDialogOpen, setInviteDialogOpen] = useState(false);
  const [inviteLink, setInviteLink] = useState('');
  const [copied, setCopied] = useState(false);
  const [loading, setLoading] = useState(false);

  const getAuthHeaders = () => {
    const token = localStorage.getItem('token');
    return token ? { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' } : {};
  };

  useEffect(() => {
    loadAICollaborators();
  }, []);

  const loadAICollaborators = async () => {
    try {
      const response = await fetch(`${API_URL}/api/collab/ai-collaborators`, {
        headers: getAuthHeaders()
      });
      const data = await response.json();
      if (data.success) {
        setAiCollaborators(data.collaborators);
      }
    } catch (error) {
      console.error('Failed to load AI collaborators:', error);
    }
  };

  const createSession = async () => {
    setLoading(true);
    try {
      const response = await fetch(`${API_URL}/api/collab/session/create`, {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify({ project_id: projectId })
      });
      const data = await response.json();
      if (data.success) {
        setSession(data.session);
        toast.success('🎮 Collaboration session started!');
      }
    } catch (error) {
      console.error('Failed to create session:', error);
      toast.error('Failed to create session');
    } finally {
      setLoading(false);
    }
  };

  const createInvite = async () => {
    if (!session) return;
    try {
      const response = await fetch(`${API_URL}/api/collab/invite/create`, {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify({ session_id: session.session_id, expires_in_hours: 24 })
      });
      const data = await response.json();
      if (data.success) {
        const fullLink = `${window.location.origin}/join/${data.invite_code}`;
        setInviteLink(fullLink);
        setInviteDialogOpen(true);
        toast.success('Invite link created!');
      }
    } catch (error) {
      console.error('Failed to create invite:', error);
      toast.error('Failed to create invite');
    }
  };

  const copyInvite = () => {
    navigator.clipboard.writeText(inviteLink);
    setCopied(true);
    toast.success('Link copied!');
    setTimeout(() => setCopied(false), 2000);
  };

  const inviteAI = async (aiName) => {
    if (!session) return;
    try {
      const response = await fetch(`${API_URL}/api/collab/invite-ai`, {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify({ session_id: session.session_id, ai_name: aiName })
      });
      const data = await response.json();
      if (data.success) {
        setSession(data.session);
        toast.success(`${aiCollaborators[aiName]?.name} joined the session!`);
        if (onLayoutChange) onLayoutChange(data.session.layout);
      } else {
        toast.error(data.error || 'Failed to invite AI');
      }
    } catch (error) {
      console.error('Failed to invite AI:', error);
      toast.error('Failed to invite AI');
    }
  };

  const kickParticipant = async (participantId) => {
    if (!session) return;
    try {
      const response = await fetch(`${API_URL}/api/collab/kick`, {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify({ session_id: session.session_id, participant_id: participantId })
      });
      const data = await response.json();
      if (data.success) {
        setSession(data.session);
        toast.success('Participant removed');
        if (onLayoutChange) onLayoutChange(data.session.layout);
      }
    } catch (error) {
      console.error('Failed to kick participant:', error);
      toast.error('Failed to kick participant');
    }
  };

  const controlSession = async (action, params = {}) => {
    if (!session) return;
    try {
      const response = await fetch(`${API_URL}/api/collab/session/${session.session_id}/control`, {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify({ action, ...params })
      });
      const data = await response.json();
      if (data.success) {
        setSession(data.session);
      }
    } catch (error) {
      console.error('Control action failed:', error);
    }
  };

  const endSession = async () => {
    if (!session) return;
    try {
      const response = await fetch(`${API_URL}/api/collab/session/${session.session_id}`, {
        method: 'DELETE',
        headers: getAuthHeaders()
      });
      const data = await response.json();
      if (data.success) {
        setSession(null);
        toast.success('Session ended');
        if (onLayoutChange) onLayoutChange('single');
      }
    } catch (error) {
      console.error('Failed to end session:', error);
    }
  };

  if (!session) {
    return (
      <div className="p-4 bg-slate-900 rounded-lg border border-slate-800">
        <div className="text-center">
          <Users className="h-8 w-8 mx-auto mb-2 text-purple-400" />
          <h3 className="text-white font-medium mb-1">Live Collaboration</h3>
          <p className="text-xs text-slate-400 mb-4">
            Invite humans or AI to code together in real-time
          </p>
          <Button 
            onClick={createSession} 
            disabled={loading}
            className="bg-purple-600 hover:bg-purple-700"
          >
            <Play className="h-4 w-4 mr-2" />
            Start Session
          </Button>
        </div>
      </div>
    );
  }

  return (
    <div className="bg-slate-900 rounded-lg border border-slate-800 overflow-hidden">
      {/* Header */}
      <div className="p-3 border-b border-slate-800 bg-slate-800/50">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Users className="h-4 w-4 text-purple-400" />
            <span className="text-sm font-medium text-white">Live Session</span>
            <span className="text-xs bg-green-600/30 text-green-300 px-2 py-0.5 rounded animate-pulse">
              LIVE
            </span>
          </div>
          <div className="flex items-center gap-1">
            {LAYOUT_ICONS[session.layout]}
            <span className="text-xs text-slate-400">{session.participant_count}P</span>
          </div>
        </div>
      </div>

      {/* Participants */}
      <div className="p-3 space-y-2">
        <div className="flex items-center justify-between mb-2">
          <span className="text-xs text-slate-400">Participants</span>
          <div className="flex gap-1">
            <Button size="sm" variant="ghost" onClick={createInvite} className="h-6 px-2">
              <Link className="h-3 w-3" />
            </Button>
          </div>
        </div>

        {Object.values(session.participants).map((p) => (
          <div 
            key={p.id} 
            className={`flex items-center justify-between p-2 rounded-lg ${
              p.paused ? 'bg-slate-800/30 opacity-50' : 'bg-slate-800/50'
            }`}
            style={{ borderLeft: `3px solid ${p.color}` }}
          >
            <div className="flex items-center gap-2">
              <span className="text-lg">{p.icon}</span>
              <div>
                <div className="text-xs font-medium text-white">{p.name}</div>
                <div className="text-[10px] text-slate-400">{p.role}</div>
              </div>
            </div>
            <div className="flex items-center gap-1">
              <button
                onClick={() => controlSession('pause', { participant_id: p.id })}
                className={`p-1 rounded ${p.paused ? 'bg-green-600/20' : 'bg-slate-700'}`}
                title={p.paused ? 'Resume' : 'Pause'}
              >
                {p.paused ? <Play className="h-3 w-3 text-green-400" /> : <Pause className="h-3 w-3 text-slate-400" />}
              </button>
              {p.type !== 'human' || p.id !== session.owner_id ? (
                <button
                  onClick={() => kickParticipant(p.id)}
                  className="p-1 rounded bg-red-900/20 hover:bg-red-900/40"
                  title="Kick"
                >
                  <X className="h-3 w-3 text-red-400" />
                </button>
              ) : null}
            </div>
          </div>
        ))}

        {/* Add AI Section */}
        <div className="pt-2 border-t border-slate-800">
          <div className="text-xs text-slate-400 mb-2">Invite AI Collaborator</div>
          <div className="grid grid-cols-2 gap-2">
            {Object.entries(aiCollaborators).map(([key, ai]) => (
              <button
                key={key}
                onClick={() => inviteAI(key)}
                disabled={session.participants[`ai_${key}`]}
                className={`p-2 rounded-lg text-left transition-colors ${
                  session.participants[`ai_${key}`]
                    ? 'bg-slate-800/30 opacity-50 cursor-not-allowed'
                    : 'bg-slate-800 hover:bg-slate-700'
                }`}
              >
                <div className="flex items-center gap-2">
                  <span className="text-lg">{ai.icon}</span>
                  <div>
                    <div className="text-xs font-medium text-white">{ai.name}</div>
                    <div className="text-[10px] text-slate-500">{ai.role}</div>
                  </div>
                </div>
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Controls */}
      <div className="p-3 border-t border-slate-800 bg-slate-800/30">
        <div className="flex items-center justify-between mb-2">
          <span className="text-xs text-slate-400">Speed Dial</span>
          <Select 
            value={String(session.speed)} 
            onValueChange={(v) => controlSession('speed', { speed: parseFloat(v) })}
          >
            <SelectTrigger className="w-32 h-7 text-xs bg-slate-800 border-slate-700">
              <SelectValue />
            </SelectTrigger>
            <SelectContent className="bg-slate-800 border-slate-700">
              {SPEED_OPTIONS.map((opt) => (
                <SelectItem key={opt.value} value={String(opt.value)} className="text-white text-xs">
                  {opt.label} {opt.name}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>

        <div className="flex gap-2">
          <Button
            size="sm"
            variant="outline"
            onClick={() => controlSession('pause')}
            className="flex-1 border-slate-700"
          >
            {session.paused ? <Play className="h-3 w-3 mr-1" /> : <Pause className="h-3 w-3 mr-1" />}
            {session.paused ? 'Resume All' : 'Pause All'}
          </Button>
          <Button
            size="sm"
            variant="destructive"
            onClick={endSession}
            className="bg-red-900/50 hover:bg-red-900"
          >
            End
          </Button>
        </div>
      </div>

      {/* Invite Dialog */}
      <Dialog open={inviteDialogOpen} onOpenChange={setInviteDialogOpen}>
        <DialogContent className="bg-slate-900 border-slate-800 text-white">
          <DialogHeader>
            <DialogTitle className="flex items-center gap-2">
              <Link className="h-5 w-5 text-purple-400" />
              Invite Link
            </DialogTitle>
          </DialogHeader>
          <div className="space-y-4">
            <p className="text-sm text-slate-400">
              Share this link to invite collaborators. Expires in 24 hours.
            </p>
            <div className="flex gap-2">
              <Input 
                value={inviteLink} 
                readOnly 
                className="bg-slate-800 border-slate-700 text-white"
              />
              <Button onClick={copyInvite} className="bg-purple-600 hover:bg-purple-700">
                {copied ? <Check className="h-4 w-4" /> : <Copy className="h-4 w-4" />}
              </Button>
            </div>
            <p className="text-xs text-slate-500">
              You can kick participants anytime if they cause trouble.
            </p>
          </div>
        </DialogContent>
      </Dialog>
    </div>
  );
};

export default CollaborationPanel;
