import React, { useState, useEffect, useRef } from 'react';
import { 
  Bot, Send, Loader2, CheckCircle2, Circle, XCircle, 
  Sparkles, FileCode, FolderPlus, Play, RotateCcw,
  ChevronRight, MessageSquare, Zap, Brain
} from 'lucide-react';
import { Button } from './ui/button';
import { Textarea } from './ui/textarea';
import { ScrollArea } from './ui/scroll-area';
import { Card, CardContent } from './ui/card';
import { toast } from 'sonner';
import api from '../services/api';

const AutonomousAgentPanel = ({ 
  projectId, 
  currentCode, 
  language,
  onProjectCreate,
  onFileCreate,
  onCodeUpdate 
}) => {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [isProcessing, setIsProcessing] = useState(false);
  const [sessionId, setSessionId] = useState(null);
  const [currentPlan, setCurrentPlan] = useState([]);
  const [agentState, setAgentState] = useState('idle');
  const [pendingQuestion, setPendingQuestion] = useState(null);
  const messagesEndRef = useRef(null);

  // Auto-scroll to bottom
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  // Add message to chat
  const addMessage = (role, content, type = 'text', data = null) => {
    setMessages(prev => [...prev, {
      id: Date.now(),
      role,
      content,
      type,
      data,
      timestamp: new Date().toISOString()
    }]);
  };

  // Send message to agent
  const sendMessage = async (message = input) => {
    if (!message.trim() || isProcessing) return;

    const userMessage = message.trim();
    setInput('');
    addMessage('user', userMessage);
    setIsProcessing(true);

    try {
      const response = await api.post('/api/ai/agent/chat', {
        message: userMessage,
        session_id: sessionId,
        current_code: currentCode,
        project_id: projectId
      });

      const result = response.data;
      setSessionId(result.session_id);
      setAgentState(result.state || 'idle');

      // Handle different response types
      if (result.action === 'ask_question') {
        setPendingQuestion(result.question);
        addMessage('agent', result.message, 'text');
        addMessage('agent', result.question, 'question', {
          remainingQuestions: result.remaining_questions
        });
      } else if (result.action === 'plan_ready') {
        setCurrentPlan(result.plan || []);
        addMessage('agent', result.message, 'text');
        addMessage('agent', '', 'plan', { plan: result.plan });
        
        // Auto-execute if ready
        if (result.ready_to_execute) {
          addMessage('agent', 'Ready to start! Say "go" or click Execute to begin.', 'prompt');
        }
      } else if (result.action === 'cancelled') {
        setCurrentPlan([]);
        setPendingQuestion(null);
        addMessage('agent', result.message, 'text');
      } else {
        // Execution step result
        await handleStepResult(result);
      }
    } catch (error) {
      console.error('Agent error:', error);
      addMessage('agent', `Error: ${error.response?.data?.detail || error.message}`, 'error');
      toast.error('Agent encountered an error');
    } finally {
      setIsProcessing(false);
    }
  };

  // Handle step execution result
  const handleStepResult = async (result) => {
    addMessage('agent', result.message || result.description, 'step', {
      step: result.step,
      totalSteps: result.total_steps,
      action: result.action
    });

    // If step needs code generation
    if (result.needs_ai_generation) {
      addMessage('agent', 'Generating code with AI...', 'generating');
      
      try {
        const genResponse = await api.post('/api/ai/agent/generate-code', {
          template: result.generation_context?.template,
          context: result.generation_context,
          filename: result.generation_context?.filename,
          language: language
        });

        if (genResponse.data.success) {
          addMessage('agent', `Generated ${genResponse.data.filename}`, 'code', {
            code: genResponse.data.code,
            filename: genResponse.data.filename
          });

          // Continue to next step
          await continueExecution(genResponse.data.code);
        }
      } catch (error) {
        addMessage('agent', `Code generation failed: ${error.message}`, 'error');
      }
    }

    // If step creates a project
    if (result.action === 'create_project' && result.project_data) {
      if (onProjectCreate) {
        onProjectCreate(result.project_data);
      }
      await continueExecution();
    }

    // If step creates a file
    if (result.action === 'create_file' && result.file_data) {
      if (onFileCreate) {
        onFileCreate(result.file_data);
      }
      await continueExecution();
    }

    // If complete
    if (result.action === 'complete') {
      setAgentState('idle');
      setCurrentPlan([]);
      addMessage('agent', '✅ All done! Your project is ready to use.', 'complete', {
        filesCreated: result.files_created
      });
    }
  };

  // Continue execution
  const continueExecution = async (aiResponse = null) => {
    try {
      const response = await api.post('/api/ai/agent/execute-step', {
        session_id: sessionId,
        ai_response: aiResponse
      });

      await handleStepResult(response.data);
    } catch (error) {
      console.error('Execution error:', error);
      addMessage('agent', `Execution error: ${error.message}`, 'error');
    }
  };

  // Execute the plan
  const executePlan = async () => {
    if (!sessionId || currentPlan.length === 0) return;
    
    setIsProcessing(true);
    addMessage('agent', '🚀 Starting execution...', 'text');
    
    await continueExecution();
    setIsProcessing(false);
  };

  // Reset session
  const resetSession = async () => {
    if (sessionId) {
      try {
        await api.post('/api/ai/agent/reset', { session_id: sessionId });
      } catch (e) {
        // Ignore reset errors
      }
    }
    setSessionId(null);
    setCurrentPlan([]);
    setPendingQuestion(null);
    setAgentState('idle');
    setMessages([]);
    toast.success('Session reset');
  };

  // Render message based on type
  const renderMessage = (msg) => {
    switch (msg.type) {
      case 'question':
        return (
          <div className="bg-blue-900/30 border border-blue-700 rounded-lg p-3">
            <div className="flex items-center gap-2 text-blue-400 mb-2">
              <MessageSquare className="h-4 w-4" />
              <span className="text-sm font-medium">Question</span>
              {msg.data?.remainingQuestions > 0 && (
                <span className="text-xs text-blue-500">
                  ({msg.data.remainingQuestions} more)
                </span>
              )}
            </div>
            <p className="text-white">{msg.content}</p>
          </div>
        );

      case 'plan':
        return (
          <div className="bg-slate-800 rounded-lg p-3 space-y-2">
            <div className="flex items-center gap-2 text-purple-400">
              <Zap className="h-4 w-4" />
              <span className="text-sm font-medium">Execution Plan</span>
            </div>
            <div className="space-y-1">
              {msg.data?.plan?.map((step, i) => (
                <div key={i} className="flex items-center gap-2 text-sm">
                  {step.status === 'complete' ? (
                    <CheckCircle2 className="h-4 w-4 text-green-400" />
                  ) : step.status === 'running' ? (
                    <Loader2 className="h-4 w-4 text-blue-400 animate-spin" />
                  ) : (
                    <Circle className="h-4 w-4 text-slate-500" />
                  )}
                  <span className={step.status === 'complete' ? 'text-green-400' : 'text-slate-300'}>
                    {step.description}
                  </span>
                </div>
              ))}
            </div>
          </div>
        );

      case 'step':
        return (
          <div className="flex items-center gap-2 text-sm">
            <div className="flex items-center justify-center w-6 h-6 rounded-full bg-purple-600 text-white text-xs">
              {msg.data?.step}
            </div>
            <span className="text-slate-300">{msg.content}</span>
          </div>
        );

      case 'code':
        return (
          <div className="bg-slate-900 rounded-lg overflow-hidden">
            <div className="flex items-center justify-between px-3 py-2 bg-slate-800">
              <span className="text-sm text-slate-400">{msg.data?.filename}</span>
              <Button 
                size="sm" 
                variant="ghost"
                onClick={() => {
                  if (onCodeUpdate && msg.data?.code) {
                    onCodeUpdate(msg.data.code, msg.data.filename);
                    toast.success('Code applied!');
                  }
                }}
              >
                Apply Code
              </Button>
            </div>
            <pre className="p-3 text-xs text-green-400 overflow-x-auto max-h-60">
              {msg.data?.code?.slice(0, 500)}
              {msg.data?.code?.length > 500 && '...'}
            </pre>
          </div>
        );

      case 'generating':
        return (
          <div className="flex items-center gap-2 text-blue-400">
            <Loader2 className="h-4 w-4 animate-spin" />
            <span>{msg.content}</span>
          </div>
        );

      case 'complete':
        return (
          <div className="bg-green-900/30 border border-green-700 rounded-lg p-3">
            <div className="flex items-center gap-2 text-green-400">
              <CheckCircle2 className="h-5 w-5" />
              <span className="font-medium">{msg.content}</span>
            </div>
            {msg.data?.filesCreated?.length > 0 && (
              <div className="mt-2 text-sm text-slate-300">
                <span className="text-slate-400">Files created: </span>
                {msg.data.filesCreated.join(', ')}
              </div>
            )}
          </div>
        );

      case 'error':
        return (
          <div className="flex items-center gap-2 text-red-400">
            <XCircle className="h-4 w-4" />
            <span>{msg.content}</span>
          </div>
        );

      case 'prompt':
        return (
          <div className="flex items-center gap-2">
            <ChevronRight className="h-4 w-4 text-purple-400" />
            <span className="text-purple-300">{msg.content}</span>
          </div>
        );

      default:
        return <p className="text-slate-300">{msg.content}</p>;
    }
  };

  return (
    <div className="h-full flex flex-col bg-slate-950" data-testid="autonomous-agent-panel">
      {/* Header */}
      <div className="flex items-center justify-between px-4 py-3 border-b border-slate-800">
        <div className="flex items-center gap-2">
          <div className="p-2 rounded-lg bg-gradient-to-br from-purple-600 to-pink-600">
            <Brain className="h-5 w-5 text-white" />
          </div>
          <div>
            <h3 className="font-semibold text-white">Autonomous Agent</h3>
            <p className="text-xs text-slate-400">
              {agentState === 'idle' && 'Ready to help'}
              {agentState === 'gathering_info' && 'Gathering information...'}
              {agentState === 'planning' && 'Planning execution...'}
              {agentState === 'executing' && 'Executing plan...'}
            </p>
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

      {/* Messages */}
      <ScrollArea className="flex-1 p-4">
        <div className="space-y-4">
          {messages.length === 0 && (
            <div className="text-center py-8">
              <Sparkles className="h-12 w-12 mx-auto text-purple-400 mb-4" />
              <h4 className="text-lg font-medium text-white mb-2">
                What would you like to build?
              </h4>
              <p className="text-sm text-slate-400 mb-4">
                Try: "Build me a cool game" or "Create a todo app"
              </p>
              <div className="flex flex-wrap justify-center gap-2">
                {['Build a snake game', 'Create a weather app', 'Make a portfolio site'].map(suggestion => (
                  <Button
                    key={suggestion}
                    size="sm"
                    variant="outline"
                    className="text-xs"
                    onClick={() => {
                      setInput(suggestion);
                      sendMessage(suggestion);
                    }}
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
              <div className={`max-w-[85%] ${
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

          {isProcessing && (
            <div className="flex items-center gap-2 text-slate-400">
              <Loader2 className="h-4 w-4 animate-spin" />
              <span>Thinking...</span>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>
      </ScrollArea>

      {/* Execute Button (when plan is ready) */}
      {currentPlan.length > 0 && agentState === 'planning' && (
        <div className="px-4 py-2 border-t border-slate-800">
          <Button
            className="w-full bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700"
            onClick={executePlan}
            disabled={isProcessing}
            data-testid="execute-plan-btn"
          >
            <Play className="h-4 w-4 mr-2" />
            Execute Plan ({currentPlan.length} steps)
          </Button>
        </div>
      )}

      {/* Input */}
      <div className="p-4 border-t border-slate-800">
        <div className="flex gap-2">
          <Textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder={
              pendingQuestion 
                ? "Answer the question..." 
                : "Describe what you want to build..."
            }
            className="flex-1 bg-slate-900 border-slate-700 text-white resize-none"
            rows={2}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                sendMessage();
              }
            }}
            data-testid="agent-input"
          />
          <Button
            onClick={() => sendMessage()}
            disabled={isProcessing || !input.trim()}
            className="bg-purple-600 hover:bg-purple-700"
            data-testid="agent-send-btn"
          >
            <Send className="h-4 w-4" />
          </Button>
        </div>
      </div>
    </div>
  );
};

export default AutonomousAgentPanel;
