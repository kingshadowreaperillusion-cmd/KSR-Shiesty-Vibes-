import React, { useState, useEffect, useRef } from 'react';
import { 
  Send, Copy, Check, Loader2, Code, Bot, Crown, Skull, GraduationCap,
  FileCode, ChevronDown, Plus, FileEdit, Sparkles, Terminal, Play,
  CheckCircle2, Circle, XCircle, RefreshCw, Brain, BarChart3, Settings
} from 'lucide-react';
import { Button } from './ui/button';
import { Textarea } from './ui/textarea';
import { ScrollArea } from './ui/scroll-area';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './ui/tabs';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './ui/select';
import { toast } from 'sonner';
import { sendAIMessage, getSmartRouting, getUserAnalytics, AI_TEAM, SPECIALISTS } from '../services/aiService';
import { filesAPI as aiFilesAPI } from '../services/aiService';

// File type options for projects
const FILE_TYPES = [
  { id: 'javascript', name: 'JavaScript', ext: '.js', icon: '📜' },
  { id: 'typescript', name: 'TypeScript', ext: '.ts', icon: '💎' },
  { id: 'python', name: 'Python', ext: '.py', icon: '🐍' },
  { id: 'html', name: 'HTML', ext: '.html', icon: '🌐' },
  { id: 'css', name: 'CSS', ext: '.css', icon: '🎨' },
  { id: 'react', name: 'React JSX', ext: '.jsx', icon: '⚛️' },
  { id: 'json', name: 'JSON', ext: '.json', icon: '📋' },
  { id: 'markdown', name: 'Markdown', ext: '.md', icon: '📝' },
  { id: 'sql', name: 'SQL', ext: '.sql', icon: '🗃️' },
  { id: 'shell', name: 'Shell/Bash', ext: '.sh', icon: '💻' },
];

// Agent icons mapping
const AGENT_ICONS = {
  dooski: <Bot className="h-4 w-4" />,
  drewski: <GraduationCap className="h-4 w-4" />,
  king: <Crown className="h-4 w-4" />,
  emperor: <Skull className="h-4 w-4" />,
  auto: <Brain className="h-4 w-4" />
};

// Status icon component (moved outside to avoid re-creation on render)
const StatusIcon = ({ status }) => {
  switch (status) {
    case 'complete':
      return <CheckCircle2 className="h-3 w-3 text-green-400" />;
    case 'working':
      return <Loader2 className="h-3 w-3 text-blue-400 animate-spin" />;
    case 'error':
      return <XCircle className="h-3 w-3 text-red-400" />;
    case 'info':
      return <Circle className="h-3 w-3 text-yellow-400" />;
    default:
      return <Circle className="h-3 w-3 text-slate-400" />;
  }
};

const AITeamPanel = ({ 
  onApplyCode, 
  onCreateFile,
  onProjectCreate,
  currentCode, 
  language, 
  projectId,
  activeFileName,
  onFilesChange 
}) => {
  // State
  const [selectedAgent, setSelectedAgent] = useState('auto'); // Default to smart routing
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');
  const [isProcessing, setIsProcessing] = useState(false);
  const [generatedCode, setGeneratedCode] = useState('');
  const [codeLanguage, setCodeLanguage] = useState(language || 'javascript');
  const [workLog, setWorkLog] = useState([]);
  const [copied, setCopied] = useState(false);
  const [fileTypeMode, setFileTypeMode] = useState('agent'); // 'user' or 'agent'
  const [selectedFileType, setSelectedFileType] = useState('javascript');
  const [pendingFileAction, setPendingFileAction] = useState(null);
  const [sessionId] = useState(() => `session_${Date.now()}`);
  const [showStats, setShowStats] = useState(false);
  const [userStats, setUserStats] = useState(null);
  const [lastRouting, setLastRouting] = useState(null);
  const [showFileCreator, setShowFileCreator] = useState(false);
  const [newFileName, setNewFileName] = useState('');
  
  const chatEndRef = useRef(null);
  const workLogEndRef = useRef(null);

  // Auto-scroll chat
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  // Auto-scroll work log
  useEffect(() => {
    workLogEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [workLog]);

  // Get agent info
  const getAgentInfo = (agentId) => {
    return AI_TEAM[agentId] || AI_TEAM.dooski;
  };

  // Add work log entry
  const addWorkLog = (action, status = 'pending', details = '') => {
    const entry = {
      id: Date.now(),
      timestamp: new Date().toLocaleTimeString(),
      action,
      status,
      details
    };
    setWorkLog(prev => [...prev, entry]);
    return entry.id;
  };

  // Update work log entry
  const updateWorkLog = (id, status, details = '') => {
    setWorkLog(prev => prev.map(entry => 
      entry.id === id ? { ...entry, status, details: details || entry.details } : entry
    ));
  };

  // Handle sending message to AI
  const handleSendMessage = async () => {
    if (!inputMessage.trim() || isProcessing) return;

    const userMessage = {
      id: Date.now(),
      role: 'user',
      content: inputMessage,
      timestamp: new Date().toLocaleTimeString()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputMessage('');
    setIsProcessing(true);
    setGeneratedCode('');

    // Phase 3: Smart routing - determine which agent to use
    let actualAgent = selectedAgent;
    let routingInfo = null;
    
    if (selectedAgent === 'auto') {
      addWorkLog('🧠 Smart routing analyzing request...', 'working');
      try {
        routingInfo = await getSmartRouting(inputMessage, currentCode);
        if (routingInfo?.success) {
          actualAgent = routingInfo.suggested_agent;
          setLastRouting(routingInfo);
          addWorkLog(`Routed to ${AI_TEAM[actualAgent]?.name || actualAgent}`, 'info', 
            `Task: ${routingInfo.task_type}, Complexity: ${routingInfo.complexity}/10`);
          
          if (routingInfo.specialists?.length > 0) {
            addWorkLog(`Specialists: ${routingInfo.specialists.join(', ')}`, 'info');
          }
        }
      } catch (e) {
        console.warn('Smart routing failed, using dooski:', e);
        actualAgent = 'dooski';
      }
    }

    const agent = getAgentInfo(actualAgent);
    
    // Add to work log
    const logId = addWorkLog(`${agent.name} analyzing request...`, 'working');

    try {
      // Show thinking steps
      const thinkingSteps = [
        'Understanding your request...',
        'Analyzing code context...',
        'Planning implementation...',
        'Generating solution...'
      ];

      for (const step of thinkingSteps) {
        await new Promise(r => setTimeout(r, 400));
        updateWorkLog(logId, 'working', step);
      }

      // Get file type context
      const fileContext = fileTypeMode === 'user' 
        ? FILE_TYPES.find(f => f.id === selectedFileType)?.name 
        : 'auto-detect';

      // Phase 4: Call AI service with session ID for context memory
      const response = await sendAIMessage(
        actualAgent,
        `${inputMessage}\n\nFile type context: ${fileContext}\nCurrent file: ${activeFileName || 'none'}`,
        currentCode,
        codeLanguage,
        sessionId  // Pass session ID for conversation continuity
      );

      if (response.success) {
        updateWorkLog(logId, 'complete', 'Response generated');

        // Extract code from response if present
        const codeMatch = response.response.match(/```[\w]*\n([\s\S]*?)```/);
        if (codeMatch) {
          setGeneratedCode(codeMatch[1].trim());
          addWorkLog('Code extracted and ready', 'complete');
        }

        // Check if AI recommends file type
        if (fileTypeMode === 'agent') {
          const typeRecommendation = detectRecommendedFileType(response.response, inputMessage);
          if (typeRecommendation) {
            setSelectedFileType(typeRecommendation);
            addWorkLog(`Recommended file type: ${FILE_TYPES.find(f => f.id === typeRecommendation)?.name}`, 'info');
          }
        }

        // Phase 3: Show specialists if Emperor was used
        if (response.specialists_deployed?.length > 0) {
          addWorkLog(`Specialists deployed: ${response.specialists_deployed.join(', ')}`, 'info');
        }

        // Add AI response to chat
        const aiMessage = {
          id: Date.now() + 1,
          role: 'assistant',
          agent: actualAgent,
          content: response.response,
          timestamp: new Date().toLocaleTimeString(),
          model: response.model,
          tokens: response.tokens_used,
          taskType: response.task_type,
          complexity: response.complexity,
          specialists: response.specialists_deployed,
          wasAutoRouted: selectedAgent === 'auto'
        };

        setMessages(prev => [...prev, aiMessage]);
      } else {
        throw new Error(response.error || 'AI request failed');
      }
    } catch (error) {
      console.error('AI error:', error);
      updateWorkLog(logId, 'error', 'Request failed');
      
      toast.error('AI request failed. Using fallback response.');
      
      // Fallback response
      const fallbackMessage = {
        id: Date.now() + 1,
        role: 'assistant',
        agent: selectedAgent,
        content: `I apologize, but I encountered an issue processing your request. Please try again or rephrase your question.\n\nError: ${error.message}`,
        timestamp: new Date().toLocaleTimeString(),
        isError: true
      };
      setMessages(prev => [...prev, fallbackMessage]);
    } finally {
      setIsProcessing(false);
    }
  };

  // Detect recommended file type from AI response
  const detectRecommendedFileType = (response, query) => {
    const lowerResponse = response.toLowerCase();
    const lowerQuery = query.toLowerCase();
    
    if (lowerResponse.includes('react') || lowerResponse.includes('jsx') || lowerQuery.includes('component')) {
      return 'react';
    }
    if (lowerResponse.includes('typescript') || lowerQuery.includes('typescript')) {
      return 'typescript';
    }
    if (lowerResponse.includes('python') || lowerQuery.includes('python')) {
      return 'python';
    }
    if (lowerResponse.includes('html') || lowerQuery.includes('html') || lowerQuery.includes('webpage')) {
      return 'html';
    }
    if (lowerResponse.includes('css') || lowerQuery.includes('style') || lowerQuery.includes('css')) {
      return 'css';
    }
    if (lowerResponse.includes('sql') || lowerQuery.includes('database') || lowerQuery.includes('query')) {
      return 'sql';
    }
    return null;
  };

  // Handle copy code
  const handleCopyCode = () => {
    navigator.clipboard.writeText(generatedCode);
    setCopied(true);
    toast.success('Code copied!');
    setTimeout(() => setCopied(false), 2000);
  };

  // Handle apply code to editor
  const handleApplyCode = () => {
    if (onApplyCode && generatedCode) {
      onApplyCode(generatedCode);
      addWorkLog('Code applied to editor', 'complete');
      toast.success('Code applied to editor!');
    }
  };

  // Handle create new file with code
  const handleCreateFile = async (customFileName = null) => {
    if (!generatedCode) {
      toast.error('No code to save');
      return;
    }
    
    // If no project selected, try to create one first
    if (!projectId && onProjectCreate) {
      const logId = addWorkLog('Creating new project...', 'working');
      try {
        const newProject = await onProjectCreate({
          name: `AI-Generated-${Date.now()}`,
          language: selectedFileType
        });
        
        if (newProject?.id) {
          updateWorkLog(logId, 'complete', 'Project created');
          // Now create file in the new project
          await createFileInProject(newProject.id, customFileName);
          return;
        }
      } catch (e) {
        updateWorkLog(logId, 'error', e.message);
        toast.error('Failed to create project');
        return;
      }
    }

    await createFileInProject(projectId, customFileName);
  };

  // Helper to create file in a specific project
  const createFileInProject = async (targetProjectId, customFileName = null) => {
    const fileType = FILE_TYPES.find(f => f.id === selectedFileType);
    const fileName = customFileName || newFileName || `generated_code${fileType?.ext || '.js'}`;
    
    setPendingFileAction({ fileName, content: generatedCode });
    
    try {
      const logId = addWorkLog(`Creating file: ${fileName}`, 'working');
      
      await aiFilesAPI.create(targetProjectId, fileName, generatedCode);
      
      updateWorkLog(logId, 'complete', `${fileName} created successfully!`);
      toast.success(`Created ${fileName}`, {
        description: 'File is now in your project'
      });
      
      if (onFilesChange) {
        onFilesChange();
      }
      
      setPendingFileAction(null);
      setShowFileCreator(false);
      setNewFileName('');
    } catch (error) {
      console.error('File creation error:', error);
      addWorkLog('File creation failed', 'error', error.message);
      toast.error('Failed to create file');
      setPendingFileAction(null);
    }
  };

  // Handle key press in input
  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  // Render status icon
  const StatusIcon = ({ status }) => {
    switch (status) {
      case 'complete':
        return <CheckCircle2 className="h-3 w-3 text-green-400" />;
      case 'working':
        return <Loader2 className="h-3 w-3 text-blue-400 animate-spin" />;
      case 'error':
        return <XCircle className="h-3 w-3 text-red-400" />;
      case 'info':
        return <Circle className="h-3 w-3 text-yellow-400" />;
      default:
        return <Circle className="h-3 w-3 text-slate-400" />;
    }
  };

  return (
    <div className="h-full flex flex-col bg-slate-900 border-l border-slate-800">
      {/* Header with Agent Selection */}
      <div className="p-3 border-b border-slate-800 bg-slate-950">
        <div className="flex items-center justify-between mb-2">
          <h2 className="text-sm font-semibold text-white flex items-center gap-2">
            <Sparkles className="h-4 w-4 text-purple-400" />
            AI Team Workspace
          </h2>
          <div className="flex items-center gap-2">
            <Button
              variant="ghost"
              size="sm"
              onClick={async () => {
                setShowStats(!showStats);
                if (!userStats) {
                  const stats = await getUserAnalytics();
                  if (stats?.success) {
                    setUserStats(stats);
                  }
                }
              }}
              className="h-7 px-2 text-xs text-slate-400 hover:text-white"
              title="View AI Usage Stats"
            >
              <BarChart3 className="h-3 w-3" />
            </Button>
            <Select value={selectedAgent} onValueChange={setSelectedAgent}>
              <SelectTrigger className="w-[150px] h-7 text-xs bg-slate-800 border-slate-700">
                <SelectValue />
              </SelectTrigger>
              <SelectContent className="bg-slate-800 border-slate-700">
                {Object.entries(AI_TEAM).map(([id, agent]) => (
                  <SelectItem key={id} value={id} className="text-white hover:bg-slate-700">
                    <span className="flex items-center gap-2">
                      {agent.icon} {agent.name}
                    </span>
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
        </div>
        
        {/* Agent Tabs - including Auto */}
        <div className="flex gap-1 flex-wrap">
          {Object.entries(AI_TEAM).map(([id, agent]) => (
            <button
              key={id}
              onClick={() => setSelectedAgent(id)}
              className={`px-2 py-1 text-xs rounded transition-colors flex items-center gap-1 ${
                selectedAgent === id 
                  ? id === 'auto' 
                    ? 'bg-amber-600 text-white' 
                    : 'bg-purple-600 text-white' 
                  : 'bg-slate-800 text-slate-400 hover:bg-slate-700'
              }`}
              title={agent.tagline}
            >
              {agent.icon}
              <span className="hidden sm:inline">{id === 'auto' ? 'Auto' : agent.name.split(' ')[0]}</span>
            </button>
          ))}
        </div>

        {/* Stats Panel (collapsible) */}
        {showStats && userStats && (
          <div className="mt-3 p-2 bg-slate-800/50 rounded-lg border border-slate-700">
            <div className="text-xs text-slate-300 font-medium mb-2 flex items-center gap-1">
              <BarChart3 className="h-3 w-3" />
              Your AI Usage
            </div>
            <div className="grid grid-cols-2 gap-2 text-[10px]">
              <div className="bg-slate-900/50 p-2 rounded">
                <div className="text-slate-400">Total Requests</div>
                <div className="text-white font-medium">{userStats.analytics?.total_requests || 0}</div>
              </div>
              <div className="bg-slate-900/50 p-2 rounded">
                <div className="text-slate-400">Success Rate</div>
                <div className="text-green-400 font-medium">{Math.round(userStats.analytics?.success_rate || 0)}%</div>
              </div>
            </div>
            {userStats.recommendations?.length > 0 && (
              <div className="mt-2 p-2 bg-purple-900/20 rounded text-[10px] text-purple-300">
                💡 {userStats.recommendations[0].message}
              </div>
            )}
          </div>
        )}
      </div>

      {/* Code Preview Section (Top) */}
      <div className="border-b border-slate-800 bg-slate-950 flex-shrink-0">
        <div className="p-2 flex items-center justify-between border-b border-slate-800">
          <span className="text-xs text-slate-400 flex items-center gap-1">
            <Code className="h-3 w-3" />
            Live Code Preview
          </span>
          {generatedCode && (
            <div className="flex gap-1 flex-wrap">
              <Button
                size="sm"
                variant="ghost"
                onClick={handleCopyCode}
                className="h-6 px-2 text-xs"
              >
                {copied ? <Check className="h-3 w-3" /> : <Copy className="h-3 w-3" />}
              </Button>
              <Button
                size="sm"
                variant="ghost"
                onClick={handleApplyCode}
                className="h-6 px-2 text-xs text-green-400 hover:text-green-300"
              >
                <FileEdit className="h-3 w-3 mr-1" />
                Apply
              </Button>
              <Button
                size="sm"
                variant="ghost"
                onClick={() => setShowFileCreator(true)}
                className="h-6 px-2 text-xs text-blue-400 hover:text-blue-300"
              >
                <Plus className="h-3 w-3 mr-1" />
                Save as File
              </Button>
            </div>
          )}
        </div>
        
        {/* File Creator Modal */}
        {showFileCreator && generatedCode && (
          <div className="p-3 bg-slate-900 border-b border-slate-700">
            <div className="text-xs text-slate-400 mb-2">Save generated code as:</div>
            <div className="flex gap-2 items-center">
              <input
                type="text"
                value={newFileName}
                onChange={(e) => setNewFileName(e.target.value)}
                placeholder={`Enter filename (e.g., app${FILE_TYPES.find(f => f.id === selectedFileType)?.ext || '.js'})`}
                className="flex-1 h-8 px-2 text-sm bg-slate-800 border border-slate-700 rounded text-white placeholder-slate-500"
                onKeyDown={(e) => {
                  if (e.key === 'Enter' && newFileName.trim()) {
                    handleCreateFile(newFileName.trim());
                  }
                }}
              />
              <Button
                size="sm"
                onClick={() => handleCreateFile(newFileName.trim() || undefined)}
                disabled={isProcessing}
                className="h-8 bg-green-600 hover:bg-green-700 text-xs"
              >
                {isProcessing ? <Loader2 className="h-3 w-3 animate-spin" /> : 'Create'}
              </Button>
              <Button
                size="sm"
                variant="ghost"
                onClick={() => {
                  setShowFileCreator(false);
                  setNewFileName('');
                }}
                className="h-8 text-xs"
              >
                Cancel
              </Button>
            </div>
            <div className="flex gap-2 mt-2">
              {FILE_TYPES.slice(0, 5).map(ft => (
                <button
                  key={ft.id}
                  onClick={() => {
                    setSelectedFileType(ft.id);
                    if (!newFileName.includes('.')) {
                      setNewFileName(`code${ft.ext}`);
                    }
                  }}
                  className={`px-2 py-1 text-[10px] rounded ${
                    selectedFileType === ft.id 
                      ? 'bg-purple-600 text-white' 
                      : 'bg-slate-800 text-slate-400'
                  }`}
                >
                  {ft.icon} {ft.name}
                </button>
              ))}
            </div>
          </div>
        )}
        
        <ScrollArea className="h-32 overflow-x-auto">
          {generatedCode ? (
            <pre className="p-2 text-xs font-mono text-green-400 whitespace-pre-wrap">
              {generatedCode}
            </pre>
          ) : (
            <div className="p-4 text-center text-slate-500 text-xs">
              <Code className="h-6 w-6 mx-auto mb-2 opacity-50" />
              Generated code will appear here
            </div>
          )}
        </ScrollArea>
        
        {/* Work Log */}
        <div className="border-t border-slate-800 bg-slate-900/50 max-h-20 overflow-y-auto">
          <div className="p-1 px-2 text-[10px] text-slate-500 border-b border-slate-800 flex items-center gap-1">
            <Terminal className="h-3 w-3" />
            Activity Log
          </div>
          <div className="p-1 space-y-0.5">
            {workLog.length === 0 ? (
              <div className="text-[10px] text-slate-600 px-1">No activity yet</div>
            ) : (
              workLog.slice(-5).map(entry => (
                <div key={entry.id} className="flex items-center gap-1 text-[10px] px-1">
                  <StatusIcon status={entry.status} />
                  <span className="text-slate-500">{entry.timestamp}</span>
                  <span className="text-slate-400">{entry.action}</span>
                  {entry.details && (
                    <span className="text-slate-500">- {entry.details}</span>
                  )}
                </div>
              ))
            )}
            <div ref={workLogEndRef} />
          </div>
        </div>
      </div>

      {/* Chat Section (Middle) */}
      <ScrollArea className="flex-1">
        <div className="p-3 space-y-3">
          {messages.length === 0 ? (
            <div className="text-center py-8">
              <div className="text-4xl mb-2">{getAgentInfo(selectedAgent).icon}</div>
              <h3 className="text-white font-medium">{getAgentInfo(selectedAgent).name}</h3>
              <p className="text-xs text-slate-400 mt-1">{getAgentInfo(selectedAgent).tagline}</p>
              {selectedAgent === 'auto' && (
                <div className="mt-3 p-2 bg-amber-900/20 border border-amber-800/50 rounded-lg">
                  <p className="text-xs text-amber-400">
                    🧠 Smart Routing Active - I'll analyze your request and pick the best agent!
                  </p>
                </div>
              )}
              <p className="text-xs text-slate-500 mt-3 max-w-xs mx-auto">
                Ask me anything about coding, architecture, or let me help you build something!
              </p>
            </div>
          ) : (
            messages.map(msg => (
              <div
                key={msg.id}
                className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
              >
                <div
                  className={`max-w-[85%] rounded-lg p-2 ${
                    msg.role === 'user'
                      ? 'bg-purple-600 text-white'
                      : msg.isError
                      ? 'bg-red-900/30 border border-red-800 text-red-200'
                      : 'bg-slate-800 text-slate-200'
                  }`}
                >
                  {msg.role === 'assistant' && (
                    <div className="flex flex-col gap-1 mb-1">
                      <div className="flex items-center gap-1 text-xs text-slate-400">
                        {getAgentInfo(msg.agent).icon}
                        <span>{getAgentInfo(msg.agent).name}</span>
                        {msg.wasAutoRouted && (
                          <span className="text-amber-400 text-[10px]">(auto-routed)</span>
                        )}
                        {msg.model && (
                          <span className="text-slate-500">• {msg.model}</span>
                        )}
                      </div>
                      {/* Phase 3: Show task info */}
                      {(msg.taskType || msg.complexity) && (
                        <div className="flex items-center gap-2 text-[10px]">
                          {msg.taskType && (
                            <span className="px-1.5 py-0.5 bg-slate-700 rounded text-slate-300">
                              {msg.taskType.replace('_', ' ')}
                            </span>
                          )}
                          {msg.complexity && (
                            <span className={`px-1.5 py-0.5 rounded ${
                              msg.complexity >= 7 ? 'bg-red-900/50 text-red-300' :
                              msg.complexity >= 4 ? 'bg-amber-900/50 text-amber-300' :
                              'bg-green-900/50 text-green-300'
                            }`}>
                              complexity: {msg.complexity}/10
                            </span>
                          )}
                        </div>
                      )}
                      {/* Phase 3: Show specialists */}
                      {msg.specialists?.length > 0 && (
                        <div className="flex items-center gap-1 text-[10px] text-purple-400">
                          <span>Specialists:</span>
                          {msg.specialists.map((s, i) => (
                            <span key={i} className="px-1 bg-purple-900/30 rounded">
                              {SPECIALISTS[s]?.icon || '🤖'} {SPECIALISTS[s]?.name || s}
                            </span>
                          ))}
                        </div>
                      )}
                    </div>
                  )}
                  <div className="text-sm whitespace-pre-wrap">{msg.content}</div>
                  <div className="text-[10px] text-slate-500 mt-1 flex items-center gap-2">
                    {msg.timestamp}
                    {msg.tokens > 0 && <span>• {msg.tokens} tokens</span>}
                  </div>
                </div>
              </div>
            ))
          )}
          {isProcessing && (
            <div className="flex justify-start">
              <div className="bg-slate-800 rounded-lg p-3 flex items-center gap-2">
                <Loader2 className="h-4 w-4 animate-spin text-purple-400" />
                <span className="text-sm text-slate-300">
                  {selectedAgent === 'auto' ? '🧠 Analyzing & routing...' : `${getAgentInfo(selectedAgent).name} is thinking...`}
                </span>
              </div>
            </div>
          )}
          <div ref={chatEndRef} />
        </div>
      </ScrollArea>

      {/* Input Section (Bottom) */}
      <div className="border-t border-slate-800 bg-slate-950 p-3">
        {/* File Type Selection */}
        <div className="flex items-center gap-2 mb-2">
          <div className="flex items-center gap-1">
            <button
              onClick={() => setFileTypeMode('agent')}
              className={`px-2 py-1 text-[10px] rounded ${
                fileTypeMode === 'agent' 
                  ? 'bg-purple-600 text-white' 
                  : 'bg-slate-800 text-slate-400'
              }`}
            >
              AI Recommends
            </button>
            <button
              onClick={() => setFileTypeMode('user')}
              className={`px-2 py-1 text-[10px] rounded ${
                fileTypeMode === 'user' 
                  ? 'bg-purple-600 text-white' 
                  : 'bg-slate-800 text-slate-400'
              }`}
            >
              I Choose
            </button>
          </div>
          
          {fileTypeMode === 'user' && (
            <Select value={selectedFileType} onValueChange={setSelectedFileType}>
              <SelectTrigger className="w-[130px] h-6 text-[10px] bg-slate-800 border-slate-700">
                <SelectValue />
              </SelectTrigger>
              <SelectContent className="bg-slate-800 border-slate-700">
                {FILE_TYPES.map(type => (
                  <SelectItem key={type.id} value={type.id} className="text-white hover:bg-slate-700 text-xs">
                    {type.icon} {type.name}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          )}
          
          {fileTypeMode === 'agent' && selectedFileType && (
            <span className="text-[10px] text-slate-400 flex items-center gap-1">
              <FileCode className="h-3 w-3" />
              Suggested: {FILE_TYPES.find(f => f.id === selectedFileType)?.name || 'Auto'}
            </span>
          )}
        </div>

        {/* Message Input */}
        <div className="flex gap-2">
          <Textarea
            value={inputMessage}
            onChange={(e) => setInputMessage(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder={`Ask ${getAgentInfo(selectedAgent).name}...`}
            className="flex-1 min-h-[60px] max-h-[120px] bg-slate-800 border-slate-700 text-white text-sm resize-none"
            disabled={isProcessing}
          />
          <Button
            onClick={handleSendMessage}
            disabled={!inputMessage.trim() || isProcessing}
            className="bg-purple-600 hover:bg-purple-700 h-auto"
          >
            {isProcessing ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
              <Send className="h-4 w-4" />
            )}
          </Button>
        </div>
        
        {/* Quick Actions */}
        <div className="flex gap-1 mt-2 flex-wrap">
          <button
            onClick={() => setInputMessage('Help me understand this code')}
            className="px-2 py-0.5 text-[10px] bg-slate-800 text-slate-400 rounded hover:bg-slate-700"
          >
            Explain code
          </button>
          <button
            onClick={() => setInputMessage('Fix any bugs in this code')}
            className="px-2 py-0.5 text-[10px] bg-slate-800 text-slate-400 rounded hover:bg-slate-700"
          >
            Fix bugs
          </button>
          <button
            onClick={() => setInputMessage('Optimize this code for performance')}
            className="px-2 py-0.5 text-[10px] bg-slate-800 text-slate-400 rounded hover:bg-slate-700"
          >
            Optimize
          </button>
          <button
            onClick={() => setInputMessage('Add comments to this code')}
            className="px-2 py-0.5 text-[10px] bg-slate-800 text-slate-400 rounded hover:bg-slate-700"
          >
            Add comments
          </button>
          <button
            onClick={() => {
              setMessages([]);
              setWorkLog([]);
              setGeneratedCode('');
            }}
            className="px-2 py-0.5 text-[10px] bg-slate-800 text-slate-400 rounded hover:bg-slate-700 flex items-center gap-1"
          >
            <RefreshCw className="h-2 w-2" />
            Clear
          </button>
        </div>
      </div>
    </div>
  );
};

export default AITeamPanel;
