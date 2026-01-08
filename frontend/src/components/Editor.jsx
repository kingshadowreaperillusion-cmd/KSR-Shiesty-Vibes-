import React, { useState, useEffect, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import MonacoEditor from '@monaco-editor/react';
import { mockLanguages } from '../mock';
import { Button } from './ui/button';
import { Play, Home, Share2, Terminal as TerminalIcon, Eye, Sparkles, Bot, Loader2, Save, Brain, PanelLeftClose, PanelLeftOpen, ChevronDown, ChevronUp, Folder } from 'lucide-react';
import FileTree from './FileTree';
import Terminal from './Terminal';
import Preview from './Preview';
import AIAssistant from './AIAssistant';
import AgentPanel from './AgentPanel';
import LeviathanPanel from './LeviathanPanel';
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
          </div>

        <div className="flex items-center space-x-2">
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
          className={`${sidebarCollapsed ? 'w-12' : 'w-64'} bg-slate-900 border-r border-slate-800 flex flex-col transition-all duration-300`}
        >
          {/* Collapse Toggle */}
          <button
            onClick={() => setSidebarCollapsed(!sidebarCollapsed)}
            className="h-10 flex items-center justify-center border-b border-slate-800 hover:bg-slate-800 transition-colors"
            title={sidebarCollapsed ? 'Expand sidebar' : 'Collapse sidebar'}
          >
            {sidebarCollapsed ? (
              <span className="text-slate-400">▶</span>
            ) : (
              <span className="text-slate-400">◀</span>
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
            <div className="flex-1 flex flex-col items-center py-2 space-y-2">
              {project.files.slice(0, 8).map((file, i) => (
                <button
                  key={file.id || i}
                  onClick={() => handleFileSelect(file)}
                  className={`w-8 h-8 rounded flex items-center justify-center text-xs hover:bg-slate-800 ${activeFile?.id === file.id ? 'bg-slate-800 text-blue-400' : 'text-slate-400'}`}
                  title={file.name}
                >
                  {file.name.slice(0, 2).toUpperCase()}
                </button>
              ))}
            </div>
          )}
        </div>

        {/* Editor and Output */}
        <div className="flex-1 flex flex-col overflow-hidden">
          <SplitPane split="horizontal" minSize={200} defaultSize="60%">
            {/* Code Editor Area */}
            <div className="flex h-full overflow-hidden">
              <SplitPane split="vertical" minSize={300} defaultSize={showRightPanel ? '50%' : '100%'}>
                <div className="h-full flex flex-col overflow-hidden">
                  {/* File Tab */}
                  {activeFile && (
                    <div className="h-10 bg-slate-900 border-b border-slate-800 flex items-center px-4 flex-shrink-0">
                      <span className="text-sm text-slate-300">{activeFile.name}</span>
                    </div>
                  )}
                  {/* Monaco Editor with scrolling */}
                  <div className="flex-1 overflow-hidden">
                    <MonacoEditor
                      height="100%"
                      language={getFileLanguage(activeFile?.name || '')}
                      value={code}
                      onChange={handleCodeChange}
                      theme="vs-dark"
                      options={{
                        fontSize: 14,
                        scrollBeyondLastLine: true,
                        wordWrap: 'on',
                        scrollbar: {
                          vertical: 'auto',
                          horizontal: 'auto',
                          verticalScrollbarSize: 10,
                          horizontalScrollbarSize: 10
                        },
                        minimap: { enabled: true },
                        scrollBeyondLastLine: false,
                        wordWrap: 'on',
                        automaticLayout: true
                      }}
                    />
                  </div>
                </div>

                {/* Right Panel - Leviathan, Agent, AI Chat, or Preview */}
                {showRightPanel && (
                  <div className="h-full border-l border-slate-800">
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
              </SplitPane>
            </div>

            {/* Terminal/Output */}
            {showTerminal && (
              <div className="h-full">
                <Terminal output={output} isRunning={isRunning} />
              </div>
            )}
          </SplitPane>
        </div>
      </div>

      {/* Team Dedication Modal */}
      <TeamDedication />
      
      {/* Command Button */}
      <CommandButton />
    </div>
  );
};

export default Editor;