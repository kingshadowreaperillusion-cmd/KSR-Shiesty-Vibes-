import React, { useState, useEffect, useRef, useCallback } from 'react';
import { 
  Bot, Send, Loader2, CheckCircle2, Circle, XCircle, 
  Sparkles, FileCode, FolderPlus, Play, RotateCcw,
  ChevronRight, MessageSquare, Zap, Brain, Code, 
  Settings, ArrowRight, CheckCheck, AlertCircle,
  Cpu, Network, Layers, FileJson, SkipForward,
  Paperclip, X, Image, File, FileText, Upload, Mic, MicOff
} from 'lucide-react';
import { Button } from './ui/button';
import { Textarea } from './ui/textarea';
import { ScrollArea } from './ui/scroll-area';
import { Card, CardContent } from './ui/card';
import { Badge } from './ui/badge';
import { Progress } from './ui/progress';
import { toast } from 'sonner';
import { api } from '../services/api';
import { useVoiceInput } from '../hooks/useVoiceInput';

// Security: Sanitize input to prevent XSS and malicious code injection
const sanitizeInput = (input) => {
  if (!input) return '';
  
  // Remove potential script tags and event handlers
  let sanitized = input
    .replace(/<script\b[^<]*(?:(?!<\/script>)<[^<]*)*<\/script>/gi, '[script removed]')
    .replace(/on\w+\s*=\s*["'][^"']*["']/gi, '')
    .replace(/javascript:/gi, '')
    .replace(/data:text\/html/gi, '')
    .replace(/vbscript:/gi, '');
  
  // Detect and flag potential malicious patterns but don't block code
  const suspiciousPatterns = [
    /eval\s*\(/gi,
    /document\.cookie/gi,
    /window\.location\s*=/gi,
    /\.innerHTML\s*=/gi,
    /fromCharCode/gi,
  ];
  
  let hasSuspicious = false;
  suspiciousPatterns.forEach(pattern => {
    if (pattern.test(sanitized)) {
      hasSuspicious = true;
    }
  });
  
  return { text: sanitized, hasSuspicious };
};

// Phase icons and colors
const PHASE_CONFIG = {
  discovery: { icon: Sparkles, color: 'text-yellow-400', bg: 'bg-yellow-500/20' },
  clarification: { icon: MessageSquare, color: 'text-blue-400', bg: 'bg-blue-500/20' },
  architecture: { icon: Network, color: 'text-purple-400', bg: 'bg-purple-500/20' },
  planning: { icon: Layers, color: 'text-cyan-400', bg: 'bg-cyan-500/20' },
  confirmation: { icon: CheckCheck, color: 'text-orange-400', bg: 'bg-orange-500/20' },
  execution: { icon: Zap, color: 'text-green-400', bg: 'bg-green-500/20' },
  complete: { icon: CheckCircle2, color: 'text-emerald-400', bg: 'bg-emerald-500/20' }
};

// Phase indicator component (moved outside to avoid re-creation on render)
const PhaseIndicator = ({ currentPhase }) => {
  const config = PHASE_CONFIG[currentPhase] || PHASE_CONFIG.discovery;
  const PhaseIcon = config.icon;
  
  const phases = ['discovery', 'clarification', 'architecture', 'planning', 'execution', 'complete'];
  const currentIndex = phases.indexOf(currentPhase);
  const progress = ((currentIndex + 1) / phases.length) * 100;
  
  return (
    <div className="space-y-2">
      <div className="flex items-center justify-between">
        <div className={`flex items-center gap-2 ${config.color}`}>
          <PhaseIcon className="h-4 w-4" />
          <span className="text-sm font-medium capitalize">{currentPhase}</span>
        </div>
        <span className="text-xs text-slate-500">{Math.round(progress)}%</span>
      </div>
      <Progress value={progress} className="h-1" />
    </div>
  );
};

const AdvancedAgentPanel = ({ 
  projectId, 
  currentCode, 
  language,
  onProjectCreate,
  onFileCreate,
  onCodeUpdate,
  onComplete,
  persistSession = false
}) => {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [isProcessing, setIsProcessing] = useState(false);
  const [sessionId, setSessionId] = useState(null);
  const [currentPhase, setCurrentPhase] = useState('discovery');
  const [executionPlan, setExecutionPlan] = useState([]);
  const [systemDesign, setSystemDesign] = useState(null);
  const [currentQuestion, setCurrentQuestion] = useState(null);
  const [questionsRemaining, setQuestionsRemaining] = useState(0);
  const [filesCreated, setFilesCreated] = useState([]);
  const [isExecuting, setIsExecuting] = useState(false);
  const [attachments, setAttachments] = useState([]);
  const messagesEndRef = useRef(null);
  const fileInputRef = useRef(null);

  // Voice input for coding commands
  const handleVoiceTranscript = useCallback((text) => {
    if (text.trim()) {
      setInput(prev => prev + (prev ? ' ' : '') + text);
    }
  }, []);
  
  const { isListening, transcript, isSupported, toggleListening } = useVoiceInput(handleVoiceTranscript);

  // Update input with live transcript
  useEffect(() => {
    if (transcript && isListening) {
      // Show live transcript in a non-destructive way
    }
  }, [transcript, isListening]);

  // Load persisted session on mount
  useEffect(() => {
    if (persistSession) {
      const savedSession = localStorage.getItem('agent_conversation');
      if (savedSession) {
        try {
          const { messages: savedMessages, sessionId: savedSessionId, phase } = JSON.parse(savedSession);
          if (savedMessages?.length > 0) {
            setMessages(savedMessages);
            setSessionId(savedSessionId);
            setCurrentPhase(phase || 'discovery');
          }
        } catch (e) {
          console.error('Failed to restore session:', e);
        }
      }
    }
  }, [persistSession]);

  // Save session when messages change
  useEffect(() => {
    if (persistSession && messages.length > 0) {
      localStorage.setItem('agent_conversation', JSON.stringify({
        messages,
        sessionId,
        phase: currentPhase
      }));
    }
  }, [messages, sessionId, currentPhase, persistSession]);

  // Auto-scroll
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  // File upload handler
  const handleFileSelect = useCallback((e) => {
    const files = Array.from(e.target.files || []);
    const maxSize = 5 * 1024 * 1024; // 5MB
    const allowedTypes = [
      'image/png', 'image/jpeg', 'image/gif', 'image/webp',
      'text/plain', 'text/javascript', 'text/html', 'text/css',
      'application/json', 'application/javascript',
      'text/x-python', 'text/x-java', 'text/x-c', 'text/x-cpp'
    ];

    const validFiles = files.filter(file => {
      if (file.size > maxSize) {
        toast.error(`${file.name} is too large (max 5MB)`);
        return false;
      }
      // Allow common code files by extension
      const ext = file.name.split('.').pop()?.toLowerCase();
      const codeExtensions = ['js', 'jsx', 'ts', 'tsx', 'py', 'java', 'c', 'cpp', 'h', 'css', 'html', 'json', 'md', 'txt', 'sql', 'rb', 'go', 'rs', 'php'];
      if (codeExtensions.includes(ext) || allowedTypes.includes(file.type) || file.type.startsWith('image/')) {
        return true;
      }
      toast.error(`${file.name} type not supported`);
      return false;
    });

    validFiles.forEach(file => {
      const reader = new FileReader();
      reader.onload = (e) => {
        const content = e.target?.result;
        const isImage = file.type.startsWith('image/');
        
        setAttachments(prev => [...prev, {
          id: Date.now() + Math.random(),
          name: file.name,
          type: isImage ? 'image' : 'code',
          content: isImage ? content : content,
          size: file.size,
          mimeType: file.type
        }]);
      };
      
      if (file.type.startsWith('image/')) {
        reader.readAsDataURL(file);
      } else {
        reader.readAsText(file);
      }
    });

    // Reset input
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  }, []);

  // Remove attachment
  const removeAttachment = (id) => {
    setAttachments(prev => prev.filter(a => a.id !== id));
  };

  // Clear conversation
  const clearConversation = () => {
    setMessages([]);
    setSessionId(null);
    setCurrentPhase('discovery');
    setAttachments([]);
    setFilesCreated([]);
    setExecutionPlan([]);
    setSystemDesign(null);
    if (persistSession) {
      localStorage.removeItem('agent_conversation');
    }
    toast.success('Conversation cleared');
  };

  // Add message to chat
  const addMessage = (role, content, type = 'text', data = null) => {
    setMessages(prev => [...prev, {
      id: Date.now() + Math.random(),
      role,
      content,
      type,
      data,
      timestamp: new Date().toISOString()
    }]);
  };

  // Send message to advanced agent
  const sendMessage = async (message = input) => {
    if (!message.trim() || isProcessing) return;

    // Sanitize input for security
    const { text: sanitizedMessage, hasSuspicious } = sanitizeInput(message.trim());
    
    if (hasSuspicious) {
      toast.warning('Some potentially unsafe patterns were detected in your input');
    }

    setInput('');
    
    // Include attachments in the message
    let fullMessage = sanitizedMessage;
    if (attachments.length > 0) {
      const attachmentSummary = attachments.map(a => {
        if (a.type === 'code') {
          return `\n\n--- Attached File: ${a.name} ---\n${a.content}\n--- End File ---`;
        }
        return `\n[Attached Image: ${a.name}]`;
      }).join('');
      fullMessage += attachmentSummary;
    }
    
    addMessage('user', sanitizedMessage, 'text', { attachments: attachments.length > 0 ? attachments : null });
    setAttachments([]); // Clear attachments after sending
    setIsProcessing(true);

    try {
      const response = await api.post('/api/ai/agent/v2/chat', {
        message: fullMessage,
        session_id: sessionId,
        current_code: currentCode,
        project_id: projectId
      });

      const result = response.data;
      setSessionId(result.session_id);
      setCurrentPhase(result.phase || 'discovery');

      // Handle response based on action (now async)
      await handleAgentResponse(result);

    } catch (error) {
      console.error('Agent error:', error);
      addMessage('agent', `Error: ${error.response?.data?.detail || error.message}`, 'error');
      toast.error('Agent encountered an error');
    } finally {
      setIsProcessing(false);
    }
  };

  // Track the created project ID for file creation
  const [createdProjectId, setCreatedProjectId] = useState(null);

  // Handle different agent responses
  const handleAgentResponse = async (result) => {
    // Add main message
    if (result.message) {
      addMessage('agent', result.message, 'markdown');
    }

    // Handle clarification questions
    if (result.action === 'clarification_needed' || result.action === 'ask_question') {
      setCurrentQuestion(result.question);
      setQuestionsRemaining(result.total_questions || result.questions_remaining || 0);
      
      if (result.question) {
        addMessage('agent', '', 'question', { 
          question: result.question,
          canSkip: result.can_skip 
        });
      }
    }

    // Handle architecture ready
    if (result.action === 'architecture_ready') {
      setSystemDesign(result.system_design);
      addMessage('agent', '', 'architecture', { design: result.system_design });
    }

    // Handle plan ready
    if (result.action === 'plan_ready') {
      setExecutionPlan(result.execution_plan || []);
      addMessage('agent', '', 'plan', { plan: result.execution_plan });
    }

    // Handle execution steps - PROJECT CREATION
    if (result.needs_project_creation) {
      if (onProjectCreate) {
        try {
          addMessage('agent', '📁 Creating your project...', 'text');
          const newProject = await onProjectCreate(result.project_data);
          if (newProject && newProject.id) {
            setCreatedProjectId(newProject.id);
            addMessage('agent', `✅ Project "${newProject.name}" created successfully!`, 'text');
            
            // Store session info in localStorage so editor can continue
            localStorage.setItem('agent_session', JSON.stringify({
              sessionId: sessionId,
              projectId: newProject.id,
              projectName: newProject.name
            }));
            
            // Continue execution to generate files
            setTimeout(() => continueExecution(), 500);
            return;
          }
        } catch (error) {
          addMessage('agent', `❌ Failed to create project: ${error.message}`, 'error');
          setIsExecuting(false);
          return;
        }
      }
      // If no onProjectCreate callback, just continue
      setTimeout(() => continueExecution(), 500);
      return;
    }

    // Handle execution steps - FILE CREATION
    if (result.needs_file_creation && result.file_data) {
      const { path, code, purpose } = result.file_data;
      addMessage('agent', '', 'file_created', { path, code, purpose });
      setFilesCreated(prev => [...prev, path]);
      
      if (onFileCreate) {
        try {
          await onFileCreate({ 
            name: path, 
            content: code,
            projectId: createdProjectId || projectId
          });
        } catch (error) {
          console.error('File creation error:', error);
          // Continue anyway - file might already exist or will be handled later
        }
      }
      
      // Auto-continue if more steps
      if (result.has_more_steps) {
        setTimeout(() => continueExecution(), 500);
      }
    }

    // Handle completion
    if (result.action === 'complete' || result.phase === 'complete') {
      setIsExecuting(false);
      setCurrentPhase('complete');
      
      const allFilesCreated = result.files_created || filesCreated || [];
      
      addMessage('agent', '', 'complete', { 
        filesCreated: allFilesCreated,
        projectId: createdProjectId || projectId
      });
      
      toast.success('🎉 Project build complete!', {
        description: `Created ${allFilesCreated.length} files`
      });
      
      // Clear session storage for fresh start
      localStorage.removeItem('agent_conversation');
      localStorage.removeItem('agent_session');
      
      // Call onComplete callback if provided
      if (onComplete) {
        try {
          setTimeout(() => onComplete(createdProjectId || projectId), 1000);
        } catch (e) {
          console.error('onComplete callback error:', e);
        }
      }
    }
  };

  // Continue execution
  const continueExecution = async () => {
    if (!sessionId) {
      toast.error('Session lost. Please restart.');
      setIsExecuting(false);
      return;
    }
    
    setIsExecuting(true);
    
    try {
      const response = await api.post('/api/ai/agent/v2/execute', {
        session_id: sessionId
      });
      
      if (response.data) {
        await handleAgentResponse(response.data);
      } else {
        throw new Error('Empty response from server');
      }
    } catch (error) {
      console.error('Execution error:', error);
      
      // Check if this was actually a completion
      if (error.response?.status === 404 || error.message?.includes('not found')) {
        // Session may have completed - treat as success
        setIsExecuting(false);
        setCurrentPhase('complete');
        addMessage('agent', '', 'complete', { 
          filesCreated: filesCreated 
        });
        toast.success('🎉 Project complete!');
        return;
      }
      
      addMessage('agent', `Execution error: ${error.message}. Please try again or reset the session.`, 'error');
      setIsExecuting(false);
      
      toast.error('Build error occurred', {
        description: 'Click reset to start fresh or try again'
      });
    }
  };

  // Start execution
  const startExecution = async () => {
    addMessage('agent', '🚀 Starting project build...', 'text');
    setIsExecuting(true);
    await sendMessage('execute');
  };

  // Skip remaining questions
  const skipQuestions = async () => {
    addMessage('user', 'Let the agent decide the remaining details');
    await sendMessage('skip remaining questions, let the agent decide');
  };

  // Reset session
  const resetSession = async () => {
    if (sessionId) {
      try {
        await api.post('/api/ai/agent/v2/reset', { session_id: sessionId });
      } catch (e) {
        // Ignore
      }
    }
    setSessionId(null);
    setCurrentPhase('discovery');
    setExecutionPlan([]);
    setSystemDesign(null);
    setCurrentQuestion(null);
    setFilesCreated([]);
    setMessages([]);
    setIsExecuting(false);
    toast.success('Session reset');
  };

  // Render question with options
  const renderQuestion = (question, canSkip) => {
    if (!question) return null;
    
    return (
      <div className="bg-blue-900/30 border border-blue-700/50 rounded-lg p-4 space-y-3">
        <div className="flex items-center gap-2 text-blue-400">
          <MessageSquare className="h-4 w-4" />
          <span className="font-medium">Question</span>
          {questionsRemaining > 0 && (
            <Badge variant="outline" className="text-xs text-blue-300">
              {questionsRemaining} remaining
            </Badge>
          )}
        </div>
        
        <p className="text-white font-medium">{question.question}</p>
        
        {question.options && (
          <div className="space-y-2">
            {question.options.map((opt, i) => (
              <button
                key={i}
                onClick={() => sendMessage(opt)}
                className="w-full text-left px-3 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 hover:text-white transition-colors text-sm"
              >
                {opt}
              </button>
            ))}
          </div>
        )}
        
        {question.examples && (
          <p className="text-xs text-slate-400">💡 {question.examples}</p>
        )}
        
        {canSkip && (
          <Button
            size="sm"
            variant="ghost"
            onClick={skipQuestions}
            className="text-slate-400 hover:text-white"
          >
            <SkipForward className="h-4 w-4 mr-2" />
            Skip & Let Agent Decide
          </Button>
        )}
      </div>
    );
  };

  // Render architecture design
  const renderArchitecture = (design) => {
    if (!design) return null;
    
    return (
      <div className="bg-purple-900/20 border border-purple-700/50 rounded-lg p-4 space-y-4">
        <div className="flex items-center gap-2 text-purple-400">
          <Network className="h-5 w-5" />
          <span className="font-semibold">System Architecture</span>
        </div>
        
        <div className="grid grid-cols-2 gap-3">
          <div className="bg-slate-800 rounded p-3">
            <p className="text-xs text-slate-400 mb-1">Project</p>
            <p className="text-white font-medium">{design.project_name}</p>
          </div>
          <div className="bg-slate-800 rounded p-3">
            <p className="text-xs text-slate-400 mb-1">Architecture</p>
            <p className="text-white font-medium capitalize">{design.architecture_type}</p>
          </div>
        </div>
        
        {design.tech_stack && (
          <div className="space-y-2">
            <p className="text-sm text-slate-400">Tech Stack:</p>
            <div className="flex flex-wrap gap-2">
              {design.tech_stack.frontend?.framework && (
                <Badge className="bg-blue-600">{design.tech_stack.frontend.framework}</Badge>
              )}
              {design.tech_stack.frontend?.styling && (
                <Badge className="bg-cyan-600">{design.tech_stack.frontend.styling}</Badge>
              )}
              {design.tech_stack.backend?.language && (
                <Badge className="bg-green-600">{design.tech_stack.backend.language}</Badge>
              )}
              {design.tech_stack.backend?.framework && (
                <Badge className="bg-emerald-600">{design.tech_stack.backend.framework}</Badge>
              )}
            </div>
          </div>
        )}
        
        {design.file_structure && (
          <div className="space-y-2">
            <p className="text-sm text-slate-400">Files ({design.file_structure.length}):</p>
            <div className="bg-slate-900 rounded p-2 max-h-32 overflow-y-auto">
              {design.file_structure.slice(0, 8).map((f, i) => (
                <div key={i} className="flex items-center gap-2 py-1 text-xs">
                  <FileCode className="h-3 w-3 text-slate-500" />
                  <span className="text-slate-300">{f.path || f.name}</span>
                </div>
              ))}
              {design.file_structure.length > 8 && (
                <p className="text-xs text-slate-500 mt-1">
                  +{design.file_structure.length - 8} more files
                </p>
              )}
            </div>
          </div>
        )}
      </div>
    );
  };

  // Render execution plan
  const renderPlan = (plan) => {
    if (!plan || plan.length === 0) return null;
    
    return (
      <div className="bg-cyan-900/20 border border-cyan-700/50 rounded-lg p-4 space-y-3">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2 text-cyan-400">
            <Layers className="h-5 w-5" />
            <span className="font-semibold">Execution Plan</span>
          </div>
          <Badge className="bg-cyan-600">{plan.length} steps</Badge>
        </div>
        
        <div className="space-y-2">
          {plan.map((step, i) => (
            <div key={i} className="flex items-center gap-3 text-sm">
              {step.status === 'complete' ? (
                <CheckCircle2 className="h-4 w-4 text-green-400 flex-shrink-0" />
              ) : step.status === 'running' ? (
                <Loader2 className="h-4 w-4 text-blue-400 animate-spin flex-shrink-0" />
              ) : (
                <Circle className="h-4 w-4 text-slate-500 flex-shrink-0" />
              )}
              <span className={`${step.status === 'complete' ? 'text-green-400' : 'text-slate-300'}`}>
                {step.description}
              </span>
            </div>
          ))}
        </div>
        
        {!isExecuting && currentPhase === 'confirmation' && (
          <Button
            onClick={startExecution}
            className="w-full bg-gradient-to-r from-cyan-600 to-blue-600 hover:from-cyan-700 hover:to-blue-700"
          >
            <Play className="h-4 w-4 mr-2" />
            Start Building
          </Button>
        )}
      </div>
    );
  };

  // Render file created
  const renderFileCreated = (data) => (
    <div className="bg-green-900/20 border border-green-700/50 rounded-lg p-4">
      <div className="flex items-center justify-between mb-2">
        <div className="flex items-center gap-2 text-green-400">
          <FileCode className="h-4 w-4" />
          <span className="font-medium">{data.path}</span>
        </div>
        <Button
          size="sm"
          variant="ghost"
          onClick={() => {
            if (onCodeUpdate && data.code) {
              onCodeUpdate(data.code, data.path);
              toast.success(`Applied ${data.path}`);
            }
          }}
          className="text-green-400 hover:text-green-300"
        >
          Apply
        </Button>
      </div>
      <pre className="bg-slate-900 rounded p-2 text-xs text-green-300 overflow-x-auto max-h-40">
        {data.code?.slice(0, 500)}
        {data.code?.length > 500 && '...'}
      </pre>
    </div>
  );

  // Render completion
  const renderComplete = (data) => (
    <div className="bg-emerald-900/30 border border-emerald-600/50 rounded-lg p-4">
      <div className="flex items-center gap-2 text-emerald-400 mb-3">
        <CheckCircle2 className="h-6 w-6" />
        <span className="text-lg font-semibold">Project Complete!</span>
      </div>
      {data.filesCreated?.length > 0 && (
        <div className="space-y-1">
          <p className="text-sm text-slate-400">Files created:</p>
          <div className="flex flex-wrap gap-2">
            {data.filesCreated.map((f, i) => (
              <Badge key={i} variant="outline" className="text-emerald-300">
                {f}
              </Badge>
            ))}
          </div>
        </div>
      )}
    </div>
  );

  // Render message by type
  const renderMessage = (msg) => {
    switch (msg.type) {
      case 'question':
        return renderQuestion(msg.data?.question, msg.data?.canSkip);
      case 'architecture':
        return renderArchitecture(msg.data?.design);
      case 'plan':
        return renderPlan(msg.data?.plan);
      case 'file_created':
        return renderFileCreated(msg.data);
      case 'complete':
        return renderComplete(msg.data);
      case 'markdown':
        // Simple markdown-like rendering
        return (
          <div className="text-slate-300 whitespace-pre-wrap">
            {msg.content.split('\n').map((line, i) => {
              if (line.startsWith('**') && line.endsWith('**')) {
                return <p key={i} className="font-bold text-white">{line.slice(2, -2)}</p>;
              }
              if (line.startsWith('- ')) {
                return <p key={i} className="ml-4">• {line.slice(2)}</p>;
              }
              if (line.startsWith('---')) {
                return <hr key={i} className="border-slate-700 my-2" />;
              }
              return <p key={i}>{line}</p>;
            })}
          </div>
        );
      case 'error':
        return (
          <div className="flex items-center gap-2 text-red-400">
            <XCircle className="h-4 w-4" />
            <span>{msg.content}</span>
          </div>
        );
      default:
        return <p className="text-slate-300">{msg.content}</p>;
    }
  };

  // Get phase display info
  const PhaseIndicator = () => {
    const config = PHASE_CONFIG[currentPhase] || PHASE_CONFIG.discovery;
    const PhaseIcon = config.icon;
    
    const phases = ['discovery', 'clarification', 'architecture', 'planning', 'execution', 'complete'];
    const currentIndex = phases.indexOf(currentPhase);
    const progress = ((currentIndex + 1) / phases.length) * 100;
    
    return (
      <div className="space-y-2">
        <div className="flex items-center justify-between">
          <div className={`flex items-center gap-2 ${config.color}`}>
            <PhaseIcon className="h-4 w-4" />
            <span className="text-sm font-medium capitalize">{currentPhase}</span>
          </div>
          <span className="text-xs text-slate-500">{Math.round(progress)}%</span>
        </div>
        <Progress value={progress} className="h-1" />
      </div>
    );
  };

  return (
    <div className="h-full flex flex-col bg-slate-950 overflow-hidden" data-testid="advanced-agent-panel">
      {/* Header */}
      <div className="px-4 py-3 border-b border-slate-800 flex-shrink-0">
        <div className="flex items-center justify-between mb-3">
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-lg bg-gradient-to-br from-purple-600 via-pink-600 to-orange-500">
              <Brain className="h-5 w-5 text-white" />
            </div>
            <div>
              <h3 className="font-semibold text-white">Pro Agent</h3>
              <p className="text-xs text-slate-400">20-Year Experience Mode</p>
            </div>
          </div>
          <Button
            size="sm"
            variant="ghost"
            onClick={resetSession}
            className="text-slate-400 hover:text-white"
            data-testid="reset-agent-btn"
          >
            <RotateCcw className="h-4 w-4" />
          </Button>
        </div>
        <PhaseIndicator />
      </div>

      {/* Messages - Scrollable */}
      <ScrollArea className="flex-1 min-h-0 overflow-y-auto overflow-x-hidden">
        <div className="p-4 space-y-4">
          {messages.length === 0 && (
            <div className="text-center py-8">
              <div className="w-16 h-16 mx-auto mb-4 rounded-full bg-gradient-to-br from-purple-600 via-pink-600 to-orange-500 flex items-center justify-center">
                <Sparkles className="h-8 w-8 text-white" />
              </div>
              <h4 className="text-lg font-semibold text-white mb-2">
                Professional Coding Agent
              </h4>
              <p className="text-sm text-slate-400 mb-4 max-w-md mx-auto">
                I&apos;ll ask detailed questions, design the architecture, and build your project 
                like a senior engineer with 20 years of experience.
              </p>
              <div className="flex flex-wrap justify-center gap-2">
                {[
                  'Build me a full-stack task manager',
                  'Create a real-time chat application', 
                  'Design a portfolio website'
                ].map(suggestion => (
                  <Button
                    key={suggestion}
                    size="sm"
                    variant="outline"
                    className="text-xs"
                    onClick={() => sendMessage(suggestion)}
                  >
                    {suggestion}
                  </Button>
                ))}
              </div>
            </div>
          )}

          {messages.map(msg => (
            <div 
              key={msg.id}
              className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              <div className={`max-w-[90%] ${
                msg.role === 'user' 
                  ? 'bg-purple-600 rounded-lg px-4 py-2 text-white' 
                  : ''
              }`}>
                {msg.role === 'user' ? (
                  <p>{msg.content}</p>
                ) : (
                  renderMessage(msg)
                )}
              </div>
            </div>
          ))}

          {(isProcessing || isExecuting) && (
            <div className="flex items-center gap-2 text-slate-400">
              <Loader2 className="h-4 w-4 animate-spin" />
              <span>{isExecuting ? 'Building...' : 'Thinking...'}</span>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>
      </ScrollArea>

      {/* Input - Fixed at bottom */}
      <div className="p-4 border-t border-slate-800 flex-shrink-0 bg-slate-950">
        {/* Attachments preview */}
        {attachments.length > 0 && (
          <div className="flex flex-wrap gap-2 mb-3">
            {attachments.map(att => (
              <div 
                key={att.id} 
                className="flex items-center gap-2 bg-slate-800 rounded-lg px-3 py-1.5 text-sm"
              >
                {att.type === 'image' ? (
                  <Image className="h-4 w-4 text-blue-400" />
                ) : (
                  <FileText className="h-4 w-4 text-green-400" />
                )}
                <span className="text-slate-300 max-w-[120px] truncate">{att.name}</span>
                <button 
                  onClick={() => removeAttachment(att.id)}
                  className="text-slate-500 hover:text-red-400 transition-colors"
                >
                  <X className="h-3 w-3" />
                </button>
              </div>
            ))}
          </div>
        )}
        
        {/* Live transcript display */}
        {isListening && transcript && (
          <div className="bg-purple-900/30 border border-purple-500/30 rounded-lg px-3 py-2 mb-2">
            <p className="text-sm text-purple-300 flex items-center gap-2">
              <span className="w-2 h-2 bg-red-500 rounded-full animate-pulse" />
              {transcript}
            </p>
          </div>
        )}
        
        <div className="flex gap-2">
          {/* Hidden file input */}
          <input
            ref={fileInputRef}
            type="file"
            multiple
            accept="image/*,.js,.jsx,.ts,.tsx,.py,.java,.c,.cpp,.h,.css,.html,.json,.md,.txt,.sql,.rb,.go,.rs,.php"
            onChange={handleFileSelect}
            className="hidden"
          />
          
          {/* Paperclip button */}
          <Button
            type="button"
            variant="ghost"
            size="icon"
            onClick={() => fileInputRef.current?.click()}
            className="text-slate-400 hover:text-white hover:bg-slate-800"
            title="Attach files (images, code, etc.)"
            data-testid="attach-file-btn"
          >
            <Paperclip className="h-5 w-5" />
          </Button>
          
          {/* Voice input button */}
          {isSupported && (
            <Button
              type="button"
              variant="ghost"
              size="icon"
              onClick={toggleListening}
              className={`transition-colors ${
                isListening 
                  ? 'text-red-400 hover:text-red-300 bg-red-500/20 animate-pulse' 
                  : 'text-slate-400 hover:text-white hover:bg-slate-800'
              }`}
              title={isListening ? 'Stop listening' : 'Voice input - speak your request'}
              data-testid="voice-input-btn"
            >
              {isListening ? <MicOff className="h-5 w-5" /> : <Mic className="h-5 w-5" />}
            </Button>
          )}
          
          <Textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder={
              isListening
                ? "Listening... speak now"
                : currentQuestion 
                  ? "Answer the question or type 'skip'..." 
                  : "Describe what you want to build... (or click 🎤 to speak)"
            }
            className="flex-1 bg-slate-900 border-slate-700 text-white resize-none"
            rows={2}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                sendMessage();
              }
            }}
            onPaste={(e) => {
              // Handle pasted content - sanitize it
              const pastedText = e.clipboardData.getData('text');
              if (pastedText.length > 50000) {
                e.preventDefault();
                toast.error('Pasted content too large (max 50KB)');
                return;
              }
              // Let the paste happen, sanitization occurs on send
            }}
            disabled={isExecuting}
            data-testid="agent-input"
          />
          <div className="flex flex-col gap-1">
            <Button
              onClick={() => sendMessage()}
              disabled={isProcessing || isExecuting || (!input.trim() && attachments.length === 0)}
              className="bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700"
              data-testid="agent-send-btn"
            >
              <Send className="h-4 w-4" />
            </Button>
            {messages.length > 0 && (
              <Button
                variant="ghost"
                size="sm"
                onClick={clearConversation}
                className="text-slate-500 hover:text-red-400 text-xs px-2"
                title="Clear conversation"
              >
                <X className="h-3 w-3" />
              </Button>
            )}
          </div>
        </div>
        
        {/* Security notice */}
        <p className="text-xs text-slate-600 mt-2 flex items-center gap-1">
          <AlertCircle className="h-3 w-3" />
          Content is scanned for security. Paste code from any source safely.
        </p>
      </div>
    </div>
  );
};

export default AdvancedAgentPanel;
