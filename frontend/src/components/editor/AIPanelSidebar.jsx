import React from 'react';
import { Users, MessageSquare, Shield, PanelRightClose, PanelRightOpen, Brain, Sparkles } from 'lucide-react';
import AITeamPanel from '../AITeamPanel';
import PersistentChatPanel from '../PersistentChatPanel';
import OrchestrationPanel from '../OrchestrationPanel';
import CodeReviewPanel from '../CodeReviewPanel';
import AutonomousAgentPanel from '../AutonomousAgentPanel';
import AdvancedAgentPanel from '../AdvancedAgentPanel';

const AIPanelSidebar = ({
  code,
  language,
  projectId,
  activeFileName,
  selectedAgent,
  collapsed,
  activeTab,
  onToggleCollapse,
  onTabChange,
  onApplyCode,
  onFilesChange,
  onProjectCreate,
  onFileCreate,
}) => {
  return (
    <div 
      className={`${collapsed ? 'w-12' : 'w-[380px]'} flex-shrink-0 transition-all duration-300 flex flex-col`}
      data-testid="ai-panel-sidebar"
    >
      {/* Collapse Toggle */}
      <button
        onClick={onToggleCollapse}
        className="h-10 flex items-center justify-center border-b border-slate-800 bg-slate-900 hover:bg-slate-800 transition-colors gap-2"
        title={collapsed ? 'Expand AI Panel' : 'Collapse AI Panel'}
        data-testid="ai-panel-toggle"
      >
        {collapsed ? (
          <PanelRightOpen className="h-4 w-4 text-purple-400" />
        ) : (
          <>
            <Users className="h-4 w-4 text-purple-400" />
            <span className="text-xs text-purple-400 flex-1 text-left">AI Team</span>
            <PanelRightClose className="h-4 w-4 text-purple-400" />
          </>
        )}
      </button>
      
      {/* AI Team Panel Content with Phase 5 Features */}
      {!collapsed && (
        <div 
          className="flex-1 min-h-0 overflow-auto flex flex-col"
          style={{ WebkitOverflowScrolling: 'touch', overscrollBehavior: 'contain' }}
        >
          {/* Tab Selector for AI Panel */}
          <div className="flex border-b border-slate-800 bg-slate-950 flex-shrink-0 overflow-x-auto">
            <button
              onClick={() => onTabChange('agent')}
              className={`flex-1 px-2 py-2 text-xs font-medium flex items-center justify-center gap-1 transition-colors whitespace-nowrap ${
                activeTab === 'agent' 
                  ? 'text-pink-400 border-b-2 border-pink-400 bg-slate-900/50' 
                  : 'text-slate-400 hover:text-slate-300'
              }`}
              data-testid="autonomous-agent-tab"
              title="Pro Agent - 20 Year Experience Mode"
            >
              <Sparkles className="h-3 w-3" />
              Pro
            </button>
            <button
              onClick={() => onTabChange('simple')}
              className={`flex-1 px-2 py-2 text-xs font-medium flex items-center justify-center gap-1 transition-colors whitespace-nowrap ${
                activeTab === 'simple' 
                  ? 'text-purple-400 border-b-2 border-purple-400 bg-slate-900/50' 
                  : 'text-slate-400 hover:text-slate-300'
              }`}
              data-testid="simple-agent-tab"
              title="Quick Agent"
            >
              <Brain className="h-3 w-3" />
              Quick
            </button>
            <button
              onClick={() => onTabChange('team')}
              className={`flex-1 px-2 py-2 text-xs font-medium flex items-center justify-center gap-1 transition-colors ${
                activeTab === 'team' 
                  ? 'text-blue-400 border-b-2 border-blue-400 bg-slate-900/50' 
                  : 'text-slate-400 hover:text-slate-300'
              }`}
              data-testid="ai-team-tab"
            >
              <Users className="h-3 w-3" />
              Team
            </button>
            <button
              onClick={() => onTabChange('chat')}
              className={`flex-1 px-2 py-2 text-xs font-medium flex items-center justify-center gap-1 transition-colors ${
                activeTab === 'chat' 
                  ? 'text-green-400 border-b-2 border-green-400 bg-slate-900/50' 
                  : 'text-slate-400 hover:text-slate-300'
              }`}
              data-testid="persistent-chat-tab"
            >
              <MessageSquare className="h-3 w-3" />
              Chat
            </button>
          </div>
          
          {/* Tab Content */}
          {activeTab === 'agent' ? (
            <AdvancedAgentPanel
              projectId={projectId}
              currentCode={code}
              language={language}
              onProjectCreate={onProjectCreate}
              onFileCreate={onFileCreate}
              onCodeUpdate={onApplyCode}
              persistSession={true}
            />
          ) : activeTab === 'simple' ? (
            <AutonomousAgentPanel
              projectId={projectId}
              currentCode={code}
              language={language}
              onProjectCreate={onProjectCreate}
              onFileCreate={onFileCreate}
              onCodeUpdate={onApplyCode}
            />
          ) : activeTab === 'team' ? (
            <>
              {/* Main AI Chat Panel */}
              <div className="flex-1 overflow-hidden min-h-0">
                <AITeamPanel
                  onApplyCode={onApplyCode}
                  onCreateFile={onFileCreate}
                  onProjectCreate={onProjectCreate}
                  currentCode={code}
                  language={language}
                  projectId={projectId}
                  activeFileName={activeFileName}
                  onFilesChange={onFilesChange}
                />
              </div>
              
              {/* Phase 5: Code Review Panel */}
              <div className="border-t border-slate-800 flex-shrink-0">
                <CodeReviewPanel
                  code={code}
                  language={language}
                />
              </div>
              
              {/* Phase 5: Orchestration Panel */}
              <div className="border-t border-slate-800 flex-shrink-0">
                <OrchestrationPanel
                  code={code}
                  language={language}
                  onCodeUpdate={onApplyCode}
                />
              </div>
            </>
          ) : (
            /* Persistent Chat Panel with File Uploads & Security */
            <PersistentChatPanel
              currentCode={code}
              language={language}
              selectedAgent={selectedAgent}
              onApplyCode={onApplyCode}
              projectId={projectId}
            />
          )}
        </div>
      )}
      
      {/* Collapsed State */}
      {collapsed && <CollapsedAIIcons onExpand={onToggleCollapse} />}
    </div>
  );
};

const CollapsedAIIcons = ({ onExpand }) => (
  <div className="flex-1 bg-slate-900 flex flex-col items-center py-4 space-y-3">
    <button
      onClick={onExpand}
      className="w-8 h-8 rounded bg-purple-600/20 flex items-center justify-center text-purple-400 hover:bg-purple-600/30"
      title="Dooski - Code Expert"
    >
      🤖
    </button>
    <button
      onClick={onExpand}
      className="w-8 h-8 rounded bg-green-600/20 flex items-center justify-center text-green-400 hover:bg-green-600/30"
      title="Drewski - Assistant"
    >
      🎓
    </button>
    <button
      onClick={onExpand}
      className="w-8 h-8 rounded bg-amber-600/20 flex items-center justify-center text-amber-400 hover:bg-amber-600/30"
      title="King Shadow Reaper - Architect"
    >
      👑
    </button>
    <button
      onClick={onExpand}
      className="w-8 h-8 rounded bg-red-600/20 flex items-center justify-center text-red-400 hover:bg-red-600/30"
      title="Emperor Reaperus Prime - Supreme Orchestrator"
    >
      💀
    </button>
    <div className="border-t border-slate-800 w-full my-2" />
    <button
      onClick={onExpand}
      className="w-8 h-8 rounded bg-amber-600/20 flex items-center justify-center text-amber-400 hover:bg-amber-600/30"
      title="Code Review"
    >
      🛡️
    </button>
    <button
      onClick={onExpand}
      className="w-8 h-8 rounded bg-purple-600/20 flex items-center justify-center text-purple-400 hover:bg-purple-600/30"
      title="Orchestration"
    >
      ⚡
    </button>
  </div>
);

export default AIPanelSidebar;
