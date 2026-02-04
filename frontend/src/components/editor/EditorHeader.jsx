import React from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from '../ui/button';
import { 
  Play, Home, Share2, Terminal as TerminalIcon, Eye, Sparkles, 
  Bot, Loader2, Brain, Users, Wand2, Gamepad2, Mic 
} from 'lucide-react';
import { mockLanguages } from '../../mock';
import SecurityHUD from '../SecurityHUD';
import DraftsManager from '../DraftsManager';
import GitHubSync from '../GitHubSync';
import HelpDialog from '../HelpDialog';
import SettingsPanel from '../SettingsPanel';

const BANNER_URL = "https://customer-assets.emergentagent.com/job_shiesty-code/artifacts/w1j6xht1_file_00000000ca687230b5e2dbac21300dc9%20%281%29.png";

const EditorHeader = ({
  project,
  showAITeam,
  showLeviathan,
  showAgent,
  showAI,
  showTerminal,
  showPreview,
  isRunning,
  saving,
  onToggleAITeam,
  onTogglePanel,
  onToggleTerminal,
  onRun,
  onShare,
  onOpenOmniUI,
  onOpenSplitScreen,
  onOpenVoiceAssistant,
}) => {
  const navigate = useNavigate();

  return (
    <header className="bg-slate-900 border-b border-slate-800 flex-shrink-0">
      {/* Banner Section */}
      <div className="relative h-24 overflow-hidden">
        <img 
          src={BANNER_URL} 
          alt="KSR Shiesty Vibes Banner" 
          className="w-full h-full object-cover opacity-70"
        />
        <div className="absolute inset-0 bg-gradient-to-r from-slate-900/50 via-transparent to-slate-900/50" />
        <div className="absolute inset-0 bg-gradient-to-t from-slate-900/70 via-transparent to-transparent" />
        <div className="absolute inset-0 flex items-center justify-center">
          <h1 className="text-3xl font-bold bg-gradient-to-r from-purple-400 via-pink-400 to-amber-400 bg-clip-text text-transparent drop-shadow-[0_2px_10px_rgba(0,0,0,0.8)]">
            KSR SHIESTY VIBES IDE
          </h1>
        </div>
      </div>
      
      {/* Navigation Bar */}
      <div className="h-12 flex items-center justify-between px-4">
        <div className="flex items-center space-x-4">
          <Button 
            variant="ghost" 
            size="sm" 
            onClick={() => navigate('/')} 
            className="text-slate-300 hover:text-white"
            data-testid="home-button"
          >
            <Home className="h-4 w-4 mr-2" />
            Home
          </Button>
          <div className="h-6 w-px bg-slate-700" />
          <div>
            <h2 className="text-white font-semibold">{project.name}</h2>
            <p className="text-xs text-slate-400">
              {mockLanguages.find(l => l.id === project.language)?.name}
            </p>
          </div>
          <div className="h-6 w-px bg-slate-700" />
          <SecurityHUD />
        </div>

        <div className="flex items-center space-x-2">
          <Button
            variant="ghost"
            size="sm"
            onClick={onToggleAITeam}
            className={`text-slate-300 hover:text-white ${showAITeam ? 'bg-purple-900/50 text-purple-300' : ''}`}
            data-testid="ai-team-toggle"
          >
            <Users className="h-4 w-4 mr-2" />
            AI Team
          </Button>
          <Button
            variant="ghost"
            size="sm"
            onClick={() => onTogglePanel('leviathan')}
            className={`text-slate-300 hover:text-white ${showLeviathan ? 'bg-slate-800' : ''}`}
            data-testid="leviathan-toggle"
          >
            <Brain className="h-4 w-4 mr-2" />
            Leviathan AI
          </Button>
          <Button
            variant="ghost"
            size="sm"
            onClick={() => onTogglePanel('agent')}
            className={`text-slate-300 hover:text-white ${showAgent ? 'bg-slate-800' : ''}`}
            data-testid="agent-toggle"
          >
            <Bot className="h-4 w-4 mr-2" />
            AI Agent
          </Button>
          <Button
            variant="ghost"
            size="sm"
            onClick={() => onTogglePanel('ai')}
            className={`text-slate-300 hover:text-white ${showAI ? 'bg-slate-800' : ''}`}
            data-testid="chat-toggle"
          >
            <Sparkles className="h-4 w-4 mr-2" />
            Chat
          </Button>
          <Button
            variant="ghost"
            size="sm"
            onClick={onToggleTerminal}
            className={`text-slate-300 hover:text-white ${showTerminal ? 'bg-slate-800' : ''}`}
            data-testid="terminal-toggle"
          >
            <TerminalIcon className="h-4 w-4 mr-2" />
            Terminal
          </Button>
          {/* OmniUI Button */}
          <Button
            variant="ghost"
            size="sm"
            onClick={onOpenOmniUI}
            className="text-purple-400 hover:text-purple-300 hover:bg-purple-500/10"
            data-testid="omniui-toggle"
          >
            <Wand2 className="h-4 w-4 mr-2" />
            OmniUI
          </Button>
          {/* Voice UI Assistant */}
          <Button
            variant="ghost"
            size="sm"
            onClick={onOpenVoiceAssistant}
            className="text-cyan-400 hover:text-cyan-300 hover:bg-cyan-500/10"
            data-testid="voice-toggle"
          >
            <Mic className="h-4 w-4 mr-2" />
            Voice
          </Button>
          {/* N64 Split Screen Button */}
          <Button
            variant="ghost"
            size="sm"
            onClick={onOpenSplitScreen}
            className="text-pink-400 hover:text-pink-300 hover:bg-pink-500/10"
            data-testid="splitscreen-toggle"
          >
            <Gamepad2 className="h-4 w-4 mr-2" />
            Collab
          </Button>
          {project.language === 'html' && (
            <Button
              variant="ghost"
              size="sm"
              onClick={() => onTogglePanel('preview')}
              className={`text-slate-300 hover:text-white ${showPreview ? 'bg-slate-800' : ''}`}
              data-testid="preview-toggle"
            >
              <Eye className="h-4 w-4 mr-2" />
              Preview
            </Button>
          )}
          <Button
            size="sm"
            onClick={onRun}
            disabled={isRunning}
            className="bg-green-600 hover:bg-green-700 text-white"
            data-testid="run-button"
          >
            <Play className="h-4 w-4 mr-2" />
            {isRunning ? 'Running...' : 'Run'}
          </Button>
          <Button 
            variant="ghost" 
            size="sm" 
            onClick={onShare} 
            className="text-slate-300 hover:text-white"
            data-testid="share-button"
          >
            <Share2 className="h-4 w-4" />
          </Button>
          {saving && (
            <div className="flex items-center text-xs text-slate-400">
              <Loader2 className="h-3 w-3 animate-spin mr-1" />
              Saving...
            </div>
          )}
          <DraftsManager />
          <GitHubSync project={project} />
          <HelpDialog />
          <SettingsPanel />
        </div>
      </div>
    </header>
  );
};

export default EditorHeader;
