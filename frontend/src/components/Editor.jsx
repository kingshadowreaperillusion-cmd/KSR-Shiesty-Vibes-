import React, { useState, useEffect, useCallback, useMemo } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Loader2, Mic, MicOff } from 'lucide-react';
import { toast } from 'sonner';
import debounce from 'lodash.debounce';

// Sub-components
import { 
  EditorHeader, 
  FileSidebar, 
  CodeEditorPane, 
  ConsolePanel, 
  AIPanelSidebar 
} from './editor';
import TeamDedication from './TeamDedication';
import CommandButton from './CommandButton';
import OmniUI from './OmniUI';
import SplitScreenCollab from './SplitScreenCollab';
import VoiceAssistant from './VoiceAssistant';
import { Button } from './ui/button';

// Hooks
import { useVoiceCommands } from '../hooks/useVoiceCommands';

// Services
import { projectsAPI, filesAPI, executeAPI } from '../services/api';

const Editor = () => {
  const { projectId } = useParams();
  const navigate = useNavigate();
  
  // Core state
  const [project, setProject] = useState(null);
  const [loading, setLoading] = useState(true);
  const [activeFile, setActiveFile] = useState(null);
  const [code, setCode] = useState('');
  const [output, setOutput] = useState('');
  const [isRunning, setIsRunning] = useState(false);
  const [saving, setSaving] = useState(false);
  
  // Panel visibility state
  const [showPreview, setShowPreview] = useState(false);
  const [showAI, setShowAI] = useState(false);
  const [showAgent, setShowAgent] = useState(false);
  const [showLeviathan, setShowLeviathan] = useState(false);
  const [showTerminal, setShowTerminal] = useState(true);
  const [showAITeam, setShowAITeam] = useState(true);
  const [showOmniUI, setShowOmniUI] = useState(false);
  const [showSplitScreen, setShowSplitScreen] = useState(false);
  const [showVoiceAssistant, setShowVoiceAssistant] = useState(false);
  
  // Theme state for voice assistant
  const [currentTheme, setCurrentTheme] = useState({
    bg: '#0f172a',
    surface: '#1e293b',
    primary: '#8b5cf6',
    secondary: '#06b6d4',
    accent: '#f59e0b',
    text: '#f8fafc',
    muted: '#64748b'
  });
  
  // Panel collapse state
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [consoleCollapsed, setConsoleCollapsed] = useState(false);
  const [aiPanelCollapsed, setAiPanelCollapsed] = useState(false);
  const [aiPanelTab, setAiPanelTab] = useState('agent'); // Default to autonomous agent
  const [selectedAgent, setSelectedAgent] = useState('emperor');

  // Voice command handlers for IDE actions
  const voiceCommandHandlers = useMemo(() => ({
    RUN_CODE: () => handleRun(),
    SAVE_FILE: () => {
      if (activeFile) {
        setSaving(true);
        filesAPI.update(projectId, activeFile.id, { content: code })
          .then(() => toast.success('File saved!'))
          .catch(() => toast.error('Save failed'))
          .finally(() => setSaving(false));
      }
    },
    GO_HOME: () => navigate('/'),
    OPEN_TERMINAL: () => setShowTerminal(true),
    CLOSE_TERMINAL: () => setShowTerminal(false),
    OPEN_PREVIEW: () => setShowPreview(true),
    OPEN_CHAT: () => { setShowAI(true); setShowAgent(false); },
    CLOSE_CHAT: () => setShowAI(false),
    OPEN_AGENT: () => { setShowAgent(true); setShowAI(false); },
    CLOSE_AI: () => { setShowAI(false); setShowAgent(false); },
    SHARE: () => handleShare(),
    START_COLLAB: () => setShowSplitScreen(true),
    GITHUB_SYNC: () => {
      // Open GitHub sync dialog
      toast.info('Open GitHub panel to sync', { description: 'Use the GitHub button in header' });
    },
    ZOOM_IN: () => {
      const editor = document.querySelector('.monaco-editor');
      if (editor) {
        const currentSize = parseInt(getComputedStyle(editor).fontSize) || 14;
        document.documentElement.style.setProperty('--editor-font-size', `${currentSize + 2}px`);
      }
    },
    ZOOM_OUT: () => {
      const editor = document.querySelector('.monaco-editor');
      if (editor) {
        const currentSize = parseInt(getComputedStyle(editor).fontSize) || 14;
        document.documentElement.style.setProperty('--editor-font-size', `${Math.max(10, currentSize - 2)}px`);
      }
    }
  }), [activeFile, code, projectId, navigate]);

  // Initialize voice commands hook
  const { 
    isListening: isVoiceCommandActive, 
    isSupported: voiceCommandsSupported,
    toggleListening: toggleVoiceCommands,
    transcript: voiceTranscript,
    lastCommand
  } = useVoiceCommands(voiceCommandHandlers);

  // Apply theme changes from voice assistant
  const applyVoiceThemeChanges = useCallback((changes) => {
    setCurrentTheme(prev => ({ ...prev, ...changes }));
    
    // Apply to document CSS variables
    const root = document.documentElement;
    Object.entries(changes).forEach(([key, value]) => {
      root.style.setProperty(`--color-${key}`, value);
    });
    
    // Save to localStorage
    localStorage.setItem('ksr-theme', JSON.stringify({ ...currentTheme, ...changes }));
  }, [currentTheme]);

  // Load saved theme on mount
  useEffect(() => {
    const savedTheme = localStorage.getItem('ksr-theme');
    if (savedTheme) {
      try {
        const theme = JSON.parse(savedTheme);
        setCurrentTheme(theme);
        const root = document.documentElement;
        Object.entries(theme).forEach(([key, value]) => {
          root.style.setProperty(`--color-${key}`, value);
        });
      } catch (e) {
        console.error('Failed to load theme:', e);
      }
    }
  }, []);

  // Load project on mount
  useEffect(() => {
    loadProject();
  }, [projectId]);

  const loadProject = async () => {
    try {
      const fetchedProject = await projectsAPI.getById(projectId);
      setProject(fetchedProject);
      if (fetchedProject.files?.length > 0) {
        const firstFile = fetchedProject.files[0];
        setActiveFile(firstFile);
        setCode(firstFile.content || '');
      }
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

  // Handlers
  const handleFileSelect = (file) => {
    setActiveFile(file);
    setCode(file.content);
  };

  const handleCodeChange = (value) => {
    setCode(value || '');
    if (activeFile) {
      activeFile.content = value || '';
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

  // Agent callbacks for project and file creation
  const handleProjectCreate = async (projectData) => {
    try {
      toast.loading('Creating project...', { id: 'create-project' });
      const newProject = await projectsAPI.create({
        name: projectData.name || 'New Project',
        language: projectData.language || 'javascript',
        description: projectData.description || ''
      });
      toast.success(`Project "${newProject.name}" created!`, { id: 'create-project' });
      // DON'T navigate - let agent continue creating files in this project
      // Store the new project ID so agent can reference it
      return newProject;
    } catch (error) {
      console.error('Failed to create project:', error);
      toast.error('Failed to create project', { id: 'create-project' });
      throw error;
    }
  };

  const handleFileCreate = async (fileData) => {
    try {
      const targetProjectId = fileData.projectId || projectId;
      if (!targetProjectId) {
        toast.error('No project to add file to');
        return;
      }
      
      const newFile = await filesAPI.create(targetProjectId, {
        name: fileData.name || fileData.path || 'untitled.js',
        content: fileData.content || fileData.code || ''
      });
      
      toast.success(`File "${newFile.name}" created!`);
      
      // Reload project to get updated files list
      await loadProject();
      
      // If this is the current project, select the new file
      if (targetProjectId === projectId) {
        setActiveFile(newFile);
        setCode(newFile.content || '');
      }
      
      return newFile;
    } catch (error) {
      console.error('Failed to create file:', error);
      toast.error('Failed to create file');
      throw error;
    }
  };

  const toggleRightPanel = (panel) => {
    const panels = { showLeviathan, showAgent, showAI, showPreview };
    const setters = {
      leviathan: setShowLeviathan,
      agent: setShowAgent,
      ai: setShowAI,
      preview: setShowPreview
    };
    
    // Reset all panels
    Object.keys(setters).forEach(key => {
      setters[key](key === panel ? !panels[`show${key.charAt(0).toUpperCase() + key.slice(1)}`] : false);
    });
  };

  // Loading state
  if (loading || !project) {
    return (
      <div className="h-screen bg-slate-950 flex items-center justify-center" data-testid="editor-loading">
        <Loader2 className="h-8 w-8 animate-spin text-blue-400 mr-3" />
        <p className="text-white">Loading project...</p>
      </div>
    );
  }

  const showRightPanel = showLeviathan || showAgent || showAI || showPreview;

  return (
    <div className="h-screen flex flex-col bg-slate-950" data-testid="editor-container">
      {/* Header with Banner and Navigation */}
      <EditorHeader
        project={project}
        showAITeam={showAITeam}
        showLeviathan={showLeviathan}
        showAgent={showAgent}
        showAI={showAI}
        showTerminal={showTerminal}
        showPreview={showPreview}
        isRunning={isRunning}
        saving={saving}
        onToggleAITeam={() => setShowAITeam(!showAITeam)}
        onTogglePanel={toggleRightPanel}
        onToggleTerminal={() => setShowTerminal(!showTerminal)}
        onRun={handleRun}
        onShare={handleShare}
        onOpenOmniUI={() => setShowOmniUI(true)}
        onOpenSplitScreen={() => setShowSplitScreen(true)}
        onOpenVoiceAssistant={() => setShowVoiceAssistant(true)}
      />

      {/* OmniUI Modal */}
      <OmniUI 
        isOpen={showOmniUI} 
        onClose={() => setShowOmniUI(false)}
        onApplyTheme={(theme) => {
          applyVoiceThemeChanges(theme);
          toast.success('Theme applied!');
        }}
      />

      {/* Split Screen Collaboration Modal */}
      <SplitScreenCollab
        isOpen={showSplitScreen}
        onClose={() => setShowSplitScreen(false)}
        projectId={projectId}
        currentUser={JSON.parse(localStorage.getItem('user') || '{}')}
        onLayoutChange={(layout) => {
          console.log('Layout changed:', layout);
        }}
      />
      
      {/* Voice UI Assistant */}
      <VoiceAssistant
        isOpen={showVoiceAssistant}
        onClose={() => setShowVoiceAssistant(false)}
        currentTheme={currentTheme}
        onApplyChanges={applyVoiceThemeChanges}
      />

      {/* Main Content */}
      <div className="flex-1 flex overflow-hidden">
        {/* File Tree Sidebar */}
        <FileSidebar
          files={project.files}
          activeFile={activeFile}
          onFileSelect={handleFileSelect}
          projectId={projectId}
          onFilesChange={loadProject}
          collapsed={sidebarCollapsed}
          onToggleCollapse={() => setSidebarCollapsed(!sidebarCollapsed)}
        />

        {/* Editor and Output */}
        <div className="flex-1 flex flex-col overflow-hidden min-w-0">
          {/* Code Editor Area */}
          <CodeEditorPane
            activeFile={activeFile}
            code={code}
            onCodeChange={handleCodeChange}
            project={project}
            showRightPanel={showRightPanel}
            showLeviathan={showLeviathan}
            showAgent={showAgent}
            showAI={showAI}
            showPreview={showPreview}
            onApplyCode={handleApplyCode}
          />

          {/* Console */}
          <ConsolePanel
            output={output}
            isRunning={isRunning}
            collapsed={consoleCollapsed}
            onToggleCollapse={() => setConsoleCollapsed(!consoleCollapsed)}
          />
        </div>

        {/* AI Team Panel */}
        {showAITeam && (
          <AIPanelSidebar
            code={code}
            language={project.language}
            projectId={projectId}
            activeFileName={activeFile?.name}
            selectedAgent={selectedAgent}
            collapsed={aiPanelCollapsed}
            activeTab={aiPanelTab}
            onToggleCollapse={() => setAiPanelCollapsed(!aiPanelCollapsed)}
            onTabChange={setAiPanelTab}
            onApplyCode={handleApplyCode}
            onFilesChange={loadProject}
            onProjectCreate={handleProjectCreate}
            onFileCreate={handleFileCreate}
          />
        )}
      </div>

      {/* Modals and Floating Elements */}
      
      {/* Voice Commands Floating Button */}
      {voiceCommandsSupported && (
        <div className="fixed bottom-24 right-6 z-50">
          <Button
            onClick={toggleVoiceCommands}
            className={`rounded-full w-14 h-14 shadow-lg transition-all ${
              isVoiceCommandActive 
                ? 'bg-red-600 hover:bg-red-700 animate-pulse' 
                : 'bg-purple-600 hover:bg-purple-700'
            }`}
            title={isVoiceCommandActive ? 'Stop voice commands' : 'Start voice commands (say: run code, save file, open terminal...)'}
            data-testid="voice-command-btn"
          >
            {isVoiceCommandActive ? (
              <MicOff className="h-6 w-6 text-white" />
            ) : (
              <Mic className="h-6 w-6 text-white" />
            )}
          </Button>
          
          {/* Voice transcript indicator */}
          {isVoiceCommandActive && voiceTranscript && (
            <div className="absolute bottom-16 right-0 bg-slate-900 border border-purple-500 rounded-lg px-3 py-2 min-w-[200px] max-w-[300px]">
              <p className="text-xs text-purple-300 mb-1">Listening...</p>
              <p className="text-sm text-white">{voiceTranscript}</p>
            </div>
          )}
          
          {/* Last command indicator */}
          {lastCommand && Date.now() - lastCommand.timestamp < 3000 && (
            <div className="absolute bottom-16 right-0 bg-green-900/90 border border-green-500 rounded-lg px-3 py-2">
              <p className="text-xs text-green-300">Command: {lastCommand.text}</p>
            </div>
          )}
        </div>
      )}
      
      <TeamDedication />
      <CommandButton />
    </div>
  );
};

export default Editor;
