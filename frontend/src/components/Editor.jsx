import React, { useState, useEffect, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import MonacoEditor from '@monaco-editor/react';
import { mockLanguages } from '../mock';
import { Button } from './ui/button';
import { Play, Home, Share2, Terminal as TerminalIcon, Eye, Sparkles, Bot, Loader2, Save, Brain, PanelLeftClose, PanelLeftOpen, ChevronDown, ChevronUp, Folder, Users, PanelRightClose, PanelRightOpen, Shield, Zap, MessageSquare } from 'lucide-react';
import FileTree from './FileTree';
import Terminal from './Terminal';
import Preview from './Preview';
import AIAssistant from './AIAssistant';
import AgentPanel from './AgentPanel';
import LeviathanPanel from './LeviathanPanel';
import AITeamPanel from './AITeamPanel';
import PersistentChatPanel from './PersistentChatPanel';
import OrchestrationPanel from './OrchestrationPanel';
import CodeReviewPanel from './CodeReviewPanel';
import SecurityHUD from './SecurityHUD';
import TeamDedication from './TeamDedication';
import DraftsManager from './DraftsManager';
import GitHubSync from './GitHubSync';
import HelpDialog from './HelpDialog';
import CommandButton from './CommandButton';
import SettingsPanel from './SettingsPanel';
import { toast } from 'sonner';
import { projectsAPI, filesAPI, executeAPI } from '../services/api';
import debounce from 'lodash.debounce';

const Editor = () => {
  const { projectId } = useParams();
  const navigate = useNavigate();
  const [project, setProject] = useState(null);
  const [loading, setLoading] = useState(true);
  const [activeFile, setActiveFile] = useState(null);
  const [code, setCode] = useState('');
  const [output, setOutput] = useState('');
  const [isRunning, setIsRunning] = useState(false);
  const [showPreview, setShowPreview] = useState(false);
  const [showAI, setShowAI] = useState(false);
  const [showAgent, setShowAgent] = useState(false);
  const [showLeviathan, setShowLeviathan] = useState(false);
  const [showTerminal, setShowTerminal] = useState(true);
  const [saving, setSaving] = useState(false);
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [consoleCollapsed, setConsoleCollapsed] = useState(false);
  const [consoleHeight, setConsoleHeight] = useState(200);
  const [showAITeam, setShowAITeam] = useState(true); // AI Team panel on by default
  const [aiPanelCollapsed, setAiPanelCollapsed] = useState(false);
  const [aiPanelTab, setAiPanelTab] = useState('team'); // 'team' or 'chat'
  const [selectedAgent, setSelectedAgent] = useState('emperor'); // Default to Emperor

  useEffect(() => {
    loadProject();
  }, [projectId]);

  const loadProject = async () => {
    try {
      const fetchedProject = await projectsAPI.getById(projectId);
      setProject(fetchedProject);
      if (fetchedProject.files && fetchedProject.files.length > 0) {
        const firstFile = fetchedProject.files[0];
        setActiveFile(firstFile);
        setCode(firstFile.content || '');
      }
      // Show preview for HTML projects by default
      if (fetchedProject.language === 'html') {
        setShowPreview(true);
      }
    } catch (error) {
      console.error('Error loading project:', error);
      toast.error('Failed to load project');
      navigate('/');
    } finally {
      setLoading(false);
    }
  };

  const handleFileSelect = (file) => {
    setActiveFile(file);
    setCode(file.content);
  };

  // Auto-save with debounce
  const debouncedSave = useCallback(
    debounce(async (projectId, fileId, content) => {
      try {
        setSaving(true);
        await filesAPI.update(projectId, fileId, { content });
      } catch (error) {
        console.error('Auto-save failed:', error);
      } finally {
        setSaving(false);
      }
    }, 2000),
    []
  );

  const handleCodeChange = (value) => {
    setCode(value || '');
    // Update file content locally
    if (activeFile) {
      activeFile.content = value || '';
      // Auto-save
      debouncedSave(projectId, activeFile.id, value || '');
    }
  };

  const handleApplyCode = (newCode) => {
    setCode(newCode);
    if (activeFile) {
      activeFile.content = newCode;
      debouncedSave(projectId, activeFile.id, newCode);
    }
  };

  const handleRun = async () => {
    setIsRunning(true);
    setShowTerminal(true);
    setOutput('Running...');

    try {
      const result = await executeAPI.run(project.language, code);
      
      if (result.error) {
        setOutput(`Error: ${result.error}`);
      } else {
        setOutput(result.output || 'Execution completed successfully!');
      }

      // Show preview for HTML projects after running
      if (project.language === 'html') {
        setShowPreview(true);
      }
    } catch (error) {
      console.error('Execution error:', error);
      setOutput(`Execution failed: ${error.response?.data?.detail || error.message}`);
    } finally {
      setIsRunning(false);
    }
  };

  const handleShare = async () => {
    try {
      const result = await projectsAPI.share(projectId);
      const shareUrl = `${window.location.origin}/share/${result.share_token}`;
      navigator.clipboard.writeText(shareUrl);
      toast.success('Share link copied to clipboard!');
    } catch (error) {
      console.error('Share error:', error);
      toast.error('Failed to generate share link');
    }
  };

  const getLanguageForMonaco = (lang) => {
    const languageMap = {
      javascript: 'javascript',
      python: 'python',
      html: 'html',
      java: 'java',
      cpp: 'cpp',
      go: 'go',
      rust: 'rust',
      c: 'c'
    };
    return languageMap[lang] || 'javascript';
  };

  const getFileLanguage = (fileName) => {
    if (fileName.endsWith('.js')) return 'javascript';
    if (fileName.endsWith('.ts')) return 'typescript';
    if (fileName.endsWith('.py')) return 'python';
    if (fileName.endsWith('.html')) return 'html';
    if (fileName.endsWith('.css')) return 'css';
    if (fileName.endsWith('.java')) return 'java';
    if (fileName.endsWith('.cpp')) return 'cpp';
    if (fileName.endsWith('.go')) return 'go';
    if (fileName.endsWith('.rs')) return 'rust';
    if (fileName.endsWith('.c')) return 'c';
    if (fileName.endsWith('.rb')) return 'ruby';
    if (fileName.endsWith('.php')) return 'php';
    if (fileName.endsWith('.swift')) return 'swift';
    if (fileName.endsWith('.kt')) return 'kotlin';
    if (fileName.endsWith('.r')) return 'r';
    if (fileName.endsWith('.sh')) return 'shell';
    if (fileName.endsWith('.sql')) return 'sql';
    if (fileName.endsWith('.md')) return 'markdown';
    if (fileName.endsWith('.json')) return 'json';
    if (fileName.endsWith('.xml')) return 'xml';
    if (fileName.endsWith('.yaml') || fileName.endsWith('.yml')) return 'yaml';
    return 'plaintext';
  };

  const toggleRightPanel = (panel) => {
    if (panel === 'leviathan') {
      setShowLeviathan(!showLeviathan);
      setShowAgent(false);
      setShowAI(false);
      setShowPreview(false);
    } else if (panel === 'agent') {
      setShowAgent(!showAgent);
      setShowLeviathan(false);
      setShowAI(false);
      setShowPreview(false);
    } else if (panel === 'ai') {
      setShowAI(!showAI);
      setShowLeviathan(false);
      setShowAgent(false);
      setShowPreview(false);
    } else if (panel === 'preview') {
      setShowPreview(!showPreview);
      setShowLeviathan(false);
      setShowAgent(false);
      setShowAI(false);
    }
  };

  const toggleAITeam = () => {
    setShowAITeam(!showAITeam);
  };

  if (loading || !project) {
    return (
      <div className="h-screen bg-slate-950 flex items-center justify-center">
        <Loader2 className="h-8 w-8 animate-spin text-blue-400 mr-3" />
        <p className="text-white">Loading project...</p>
      </div>
    );
  }

  const showRightPanel = showLeviathan || showAgent || showAI || showPreview;

  // Banner image URL
  const bannerUrl = "https://customer-assets.emergentagent.com/job_shiesty-code/artifacts/w1j6xht1_file_00000000ca687230b5e2dbac21300dc9%20%281%29.png";

  return (
    <div className="h-screen flex flex-col bg-slate-950">
      {/* Top Bar with Banner - Large and Prominent */}
      <header className="bg-slate-900 border-b border-slate-800 flex-shrink-0">
        {/* Banner Section */}
        <div className="relative h-24 overflow-hidden">
          <img 
            src={bannerUrl} 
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
            <Button variant="ghost" size="sm" onClick={() => navigate('/')} className="text-slate-300 hover:text-white">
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
            {/* Security HUD */}
            <SecurityHUD />
          </div>

        <div className="flex items-center space-x-2">
          <Button
            variant="ghost"
            size="sm"
            onClick={toggleAITeam}
            className={`text-slate-300 hover:text-white ${showAITeam ? 'bg-purple-900/50 text-purple-300' : ''}`}
          >
            <Users className="h-4 w-4 mr-2" />
            AI Team
          </Button>
          <Button
            variant="ghost"
            size="sm"
            onClick={() => toggleRightPanel('leviathan')}
            className={`text-slate-300 hover:text-white ${showLeviathan ? 'bg-slate-800' : ''}`}
          >
            <Brain className="h-4 w-4 mr-2" />
            Leviathan AI
          </Button>
          <Button
            variant="ghost"
            size="sm"
            onClick={() => toggleRightPanel('agent')}
            className={`text-slate-300 hover:text-white ${showAgent ? 'bg-slate-800' : ''}`}
          >
            <Bot className="h-4 w-4 mr-2" />
            AI Agent
          </Button>
          <Button
            variant="ghost"
            size="sm"
            onClick={() => toggleRightPanel('ai')}
            className={`text-slate-300 hover:text-white ${showAI ? 'bg-slate-800' : ''}`}
          >
            <Sparkles className="h-4 w-4 mr-2" />
            Chat
          </Button>
          <Button
            variant="ghost"
            size="sm"
            onClick={() => setShowTerminal(!showTerminal)}
            className={`text-slate-300 hover:text-white ${showTerminal ? 'bg-slate-800' : ''}`}
          >
            <TerminalIcon className="h-4 w-4 mr-2" />
            Terminal
          </Button>
          {project.language === 'html' && (
            <Button
              variant="ghost"
              size="sm"
              onClick={() => toggleRightPanel('preview')}
              className={`text-slate-300 hover:text-white ${showPreview ? 'bg-slate-800' : ''}`}
            >
              <Eye className="h-4 w-4 mr-2" />
              Preview
            </Button>
          )}
          <Button
            size="sm"
            onClick={handleRun}
            disabled={isRunning}
            className="bg-green-600 hover:bg-green-700 text-white"
          >
            <Play className="h-4 w-4 mr-2" />
            {isRunning ? 'Running...' : 'Run'}
          </Button>
          <Button variant="ghost" size="sm" onClick={handleShare} className="text-slate-300 hover:text-white">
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

      {/* Main Content */}
      <div className="flex-1 flex overflow-hidden">
        {/* Collapsible File Tree Sidebar */}
        <div 
          className={`${sidebarCollapsed ? 'w-12' : 'w-64'} bg-slate-900 border-r border-slate-800 flex flex-col transition-all duration-300 flex-shrink-0`}
        >
          {/* Collapse Toggle */}
          <button
            onClick={() => setSidebarCollapsed(!sidebarCollapsed)}
            className="h-10 flex items-center justify-center border-b border-slate-800 hover:bg-slate-800 transition-colors gap-2"
            title={sidebarCollapsed ? 'Expand sidebar' : 'Collapse sidebar'}
          >
            {sidebarCollapsed ? (
              <PanelLeftOpen className="h-4 w-4 text-slate-400" />
            ) : (
              <>
                <Folder className="h-4 w-4 text-slate-400" />
                <span className="text-xs text-slate-400 flex-1 text-left">Files</span>
                <PanelLeftClose className="h-4 w-4 text-slate-400" />
              </>
            )}
          </button>
          
          {/* File Tree Content */}
          <div className={`flex-1 overflow-x-auto overflow-y-auto ${sidebarCollapsed ? 'hidden' : ''}`}>
            <FileTree
              files={project.files}
              activeFile={activeFile}
              onFileSelect={handleFileSelect}
              projectId={projectId}
              onFilesChange={loadProject}
            />
          </div>
          
          {/* Collapsed Icons */}
          {sidebarCollapsed && (
            <div className="flex-1 flex flex-col items-center py-2 space-y-2 overflow-y-auto">
              {project.files.slice(0, 10).map((file, i) => (
                <button
                  key={file.id || i}
                  onClick={() => handleFileSelect(file)}
                  className={`w-8 h-8 rounded flex items-center justify-center text-xs hover:bg-slate-800 transition-colors ${activeFile?.id === file.id ? 'bg-slate-800 text-blue-400' : 'text-slate-400'}`}
                  title={file.name}
                >
                  {file.name.split('.')[0].slice(0, 2).toUpperCase()}
                </button>
              ))}
            </div>
          )}
        </div>

        {/* Editor and Output */}
        <div className="flex-1 flex flex-col overflow-hidden">
          {/* Code Editor Area */}
          <div className="flex flex-1 overflow-hidden">
            {/* Main Editor */}
            <div className={`${showRightPanel ? 'flex-1' : 'flex-1'} flex flex-col overflow-hidden`}>
              {/* File Tab */}
              {activeFile && (
                <div className="h-10 bg-slate-900 border-b border-slate-800 flex items-center px-4 flex-shrink-0">
                  <span className="text-sm text-slate-300">{activeFile.name}</span>
                </div>
              )}
              {/* Monaco Editor with X/Y scrolling */}
              <div className="flex-1 overflow-hidden">
                <MonacoEditor
                  height="100%"
                  language={getFileLanguage(activeFile?.name || '')}
                  value={code}
                  onChange={handleCodeChange}
                  theme="vs-dark"
                  options={{
                    fontSize: 14,
                    minimap: { enabled: true },
                    scrollBeyondLastLine: true,
                    wordWrap: 'off',
                    automaticLayout: true,
                    scrollbar: {
                      vertical: 'visible',
                      horizontal: 'visible',
                      verticalScrollbarSize: 12,
                      horizontalScrollbarSize: 12,
                      useShadows: true
                    }
                  }}
                />
              </div>
            </div>

            {/* Center Panel - Leviathan, Agent, AI Chat, or Preview */}
            {showRightPanel && (
              <div className="w-[400px] border-l border-slate-800 overflow-hidden flex-shrink-0">
                {showLeviathan && <LeviathanPanel code={code} language={project.language} />}
                {showAgent && (
                  <AgentPanel
                    onApplyCode={handleApplyCode}
                    currentCode={code}
                    language={project.language}
                  />
                )}
                {showAI && <AIAssistant code={code} language={project.language} />}
                {showPreview && <Preview project={project} />}
              </div>
            )}
          </div>

          {/* Collapsible Console */}
          <div className={`${consoleCollapsed ? 'h-10' : 'h-48'} border-t border-slate-800 bg-slate-950 flex flex-col transition-all duration-300 flex-shrink-0`}>
            {/* Console Header with Collapse Toggle */}
            <button
              onClick={() => setConsoleCollapsed(!consoleCollapsed)}
              className="h-10 flex items-center justify-between px-4 hover:bg-slate-900 transition-colors flex-shrink-0"
            >
              <div className="flex items-center gap-2">
                <TerminalIcon className="h-4 w-4 text-slate-400" />
                <span className="text-sm text-slate-300">Console</span>
                {isRunning && (
                  <div className="flex items-center gap-1">
                    <div className="h-2 w-2 bg-blue-400 rounded-full animate-pulse" />
                    <span className="text-xs text-blue-400">Running...</span>
                  </div>
                )}
              </div>
              {consoleCollapsed ? (
                <ChevronUp className="h-4 w-4 text-slate-400" />
              ) : (
                <ChevronDown className="h-4 w-4 text-slate-400" />
              )}
            </button>
            
            {/* Console Content */}
            {!consoleCollapsed && (
              <div className="flex-1 overflow-auto p-4 font-mono text-sm">
                {isRunning ? (
                  <div className="flex items-center gap-2 text-blue-400">
                    <Loader2 className="h-4 w-4 animate-spin" />
                    <span>Executing code...</span>
                  </div>
                ) : output ? (
                  <pre className="text-green-400 whitespace-pre-wrap">{output}</pre>
                ) : (
                  <div className="text-slate-500 flex items-center gap-2">
                    <TerminalIcon className="h-4 w-4" />
                    <span>Click "Run" to execute your code</span>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>

        {/* AI Team Panel - Dedicated Right Sidebar */}
        {showAITeam && (
          <div className={`${aiPanelCollapsed ? 'w-12' : 'w-[380px]'} flex-shrink-0 transition-all duration-300 flex flex-col`}>
            {/* Collapse Toggle */}
            <button
              onClick={() => setAiPanelCollapsed(!aiPanelCollapsed)}
              className="h-10 flex items-center justify-center border-b border-slate-800 bg-slate-900 hover:bg-slate-800 transition-colors gap-2"
              title={aiPanelCollapsed ? 'Expand AI Panel' : 'Collapse AI Panel'}
            >
              {aiPanelCollapsed ? (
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
            {!aiPanelCollapsed && (
              <div className="flex-1 overflow-hidden flex flex-col">
                {/* Tab Selector for AI Panel */}
                <div className="flex border-b border-slate-800 bg-slate-950">
                  <button
                    onClick={() => setAiPanelTab('team')}
                    className={`flex-1 px-3 py-2 text-xs font-medium flex items-center justify-center gap-2 transition-colors ${
                      aiPanelTab === 'team' 
                        ? 'text-purple-400 border-b-2 border-purple-400 bg-slate-900/50' 
                        : 'text-slate-400 hover:text-slate-300'
                    }`}
                  >
                    <Users className="h-3 w-3" />
                    AI Team
                  </button>
                  <button
                    onClick={() => setAiPanelTab('chat')}
                    className={`flex-1 px-3 py-2 text-xs font-medium flex items-center justify-center gap-2 transition-colors ${
                      aiPanelTab === 'chat' 
                        ? 'text-blue-400 border-b-2 border-blue-400 bg-slate-900/50' 
                        : 'text-slate-400 hover:text-slate-300'
                    }`}
                  >
                    <MessageSquare className="h-3 w-3" />
                    Persistent Chat
                    <Shield className="h-3 w-3 text-green-400" title="Security Scanning" />
                  </button>
                </div>
                
                {/* Tab Content */}
                {aiPanelTab === 'team' ? (
                  <>
                    {/* Main AI Chat Panel */}
                    <div className="flex-1 overflow-hidden">
                      <AITeamPanel
                        onApplyCode={handleApplyCode}
                        onCreateFile={(name, content) => {
                          // File creation is handled within AITeamPanel
                        }}
                        currentCode={code}
                        language={project.language}
                        projectId={projectId}
                        activeFileName={activeFile?.name}
                        onFilesChange={loadProject}
                      />
                    </div>
                    
                    {/* Phase 5: Code Review Panel */}
                    <div className="border-t border-slate-800">
                      <CodeReviewPanel
                        code={code}
                        language={project.language}
                      />
                    </div>
                    
                    {/* Phase 5: Orchestration Panel */}
                    <div className="border-t border-slate-800">
                      <OrchestrationPanel
                        code={code}
                        language={project.language}
                        onCodeUpdate={handleApplyCode}
                      />
                    </div>
                  </>
                ) : (
                  /* Persistent Chat Panel with File Uploads & Security */
                  <PersistentChatPanel
                    currentCode={code}
                    language={project.language}
                    selectedAgent={selectedAgent}
                    onApplyCode={handleApplyCode}
                    projectId={projectId}
                  />
                )}
              </div>
            )}
            
            {/* Collapsed State */}
            {aiPanelCollapsed && (
              <div className="flex-1 bg-slate-900 flex flex-col items-center py-4 space-y-3">
                <button
                  onClick={() => setAiPanelCollapsed(false)}
                  className="w-8 h-8 rounded bg-purple-600/20 flex items-center justify-center text-purple-400 hover:bg-purple-600/30"
                  title="Dooski - Code Expert"
                >
                  🤖
                </button>
                <button
                  onClick={() => setAiPanelCollapsed(false)}
                  className="w-8 h-8 rounded bg-green-600/20 flex items-center justify-center text-green-400 hover:bg-green-600/30"
                  title="Drewski - Assistant"
                >
                  🎓
                </button>
                <button
                  onClick={() => setAiPanelCollapsed(false)}
                  className="w-8 h-8 rounded bg-amber-600/20 flex items-center justify-center text-amber-400 hover:bg-amber-600/30"
                  title="King Shadow Reaper - Architect"
                >
                  👑
                </button>
                <button
                  onClick={() => setAiPanelCollapsed(false)}
                  className="w-8 h-8 rounded bg-red-600/20 flex items-center justify-center text-red-400 hover:bg-red-600/30"
                  title="Emperor Reaperus Prime - Supreme Orchestrator"
                >
                  💀
                </button>
                <div className="border-t border-slate-800 w-full my-2" />
                <button
                  onClick={() => setAiPanelCollapsed(false)}
                  className="w-8 h-8 rounded bg-amber-600/20 flex items-center justify-center text-amber-400 hover:bg-amber-600/30"
                  title="Code Review"
                >
                  🛡️
                </button>
                <button
                  onClick={() => setAiPanelCollapsed(false)}
                  className="w-8 h-8 rounded bg-purple-600/20 flex items-center justify-center text-purple-400 hover:bg-purple-600/30"
                  title="Orchestration"
                >
                  ⚡
                </button>
              </div>
            )}
          </div>
        )}
      </div>

      {/* Team Dedication Modal */}
      <TeamDedication />
      
      {/* Command Button */}
      <CommandButton />
    </div>
  );
};

export default Editor;