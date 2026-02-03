import React, { useState, useEffect, useRef, useCallback } from 'react';
import { 
  Send, Paperclip, Image, FileCode, Shield, AlertTriangle,
  CheckCircle, XCircle, Loader2, Bot, Crown, Skull, GraduationCap,
  Upload, Trash2, Eye, Download, RefreshCw, History, MessageSquare
} from 'lucide-react';
import { Button } from './ui/button';
import { Textarea } from './ui/textarea';
import { ScrollArea } from './ui/scroll-area';
import { toast } from 'sonner';
import { sendAIMessage, chatAPI, securityAPI, AI_TEAM } from '../services/aiService';

// Agent icons mapping
const AGENT_ICONS = {
  dooski: <Bot className="h-4 w-4" />,
  drewski: <GraduationCap className="h-4 w-4" />,
  king: <Crown className="h-4 w-4" />,
  emperor: <Skull className="h-4 w-4" />,
};

// File type icons
const FILE_ICONS = {
  javascript: '📜',
  typescript: '💎',
  python: '🐍',
  html: '🌐',
  css: '🎨',
  json: '📋',
  image: '🖼️',
  design: '🎨',
  unknown: '📄'
};

const PersistentChatPanel = ({ 
  currentCode, 
  language,
  selectedAgent = 'emperor',
  onApplyCode,
  projectId
}) => {
  // State
  const [sessionId, setSessionId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [isSending, setIsSending] = useState(false);
  const [attachments, setAttachments] = useState([]);
  const [scanningFile, setScanningFile] = useState(null);
  const [showHistory, setShowHistory] = useState(false);
  const [sessions, setSessions] = useState([]);
  
  const chatEndRef = useRef(null);
  const fileInputRef = useRef(null);

  // Initialize or load session
  useEffect(() => {
    initializeSession();
  }, []);

  // Auto-scroll to bottom
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const initializeSession = async () => {
    setIsLoading(true);
    try {
      // Try to get existing sessions
      const sessionsRes = await chatAPI.getSessions();
      if (sessionsRes.success && sessionsRes.sessions.length > 0) {
        // Load most recent session
        const latestSession = sessionsRes.sessions[0];
        setSessionId(latestSession.id);
        setSessions(sessionsRes.sessions);
        
        // Load messages
        const messagesRes = await chatAPI.getMessages(latestSession.id);
        if (messagesRes.success) {
          setMessages(messagesRes.messages);
        }
      } else {
        // Create new session
        const newSession = await chatAPI.createSession('ai_chat');
        if (newSession.success) {
          setSessionId(newSession.session.id);
        }
      }
    } catch (error) {
      console.error('Session init error:', error);
      // Fallback to local session
      setSessionId(`local_${Date.now()}`);
    } finally {
      setIsLoading(false);
    }
  };

  const createNewSession = async () => {
    try {
      const newSession = await chatAPI.createSession('ai_chat');
      if (newSession.success) {
        setSessionId(newSession.session.id);
        setMessages([]);
        toast.success('New chat session created');
      }
    } catch (error) {
      console.error('Failed to create session:', error);
      toast.error('Failed to create new session');
    }
  };

  const loadSession = async (sid) => {
    setIsLoading(true);
    try {
      setSessionId(sid);
      const messagesRes = await chatAPI.getMessages(sid);
      if (messagesRes.success) {
        setMessages(messagesRes.messages);
      }
      setShowHistory(false);
    } catch (error) {
      console.error('Failed to load session:', error);
      toast.error('Failed to load session');
    } finally {
      setIsLoading(false);
    }
  };

  // Handle file selection
  const handleFileSelect = async (event) => {
    const files = Array.from(event.target.files);
    
    for (const file of files) {
      setScanningFile(file.name);
      
      try {
        // Read file content
        const content = await readFileContent(file);
        const fileType = getFileType(file.name);
        const contentType = getContentType(file.type);
        
        // Scan file for security threats
        const scanResult = await chatAPI.analyzeUpload(
          content,
          file.name,
          fileType,
          contentType
        );
        
        const attachment = {
          id: Date.now() + Math.random(),
          filename: file.name,
          file_type: fileType,
          content_type: contentType,
          content: content.substring(0, 50000), // Limit content size
          size: file.size,
          security_scan: scanResult.result
        };
        
        setAttachments(prev => [...prev, attachment]);
        
        // Show security warning if threats found
        if (!scanResult.result.overall_safe) {
          toast.warning(`⚠️ Security issues detected in ${file.name}`, {
            description: 'Review the scan results before proceeding'
          });
        } else {
          toast.success(`✅ ${file.name} scanned - Safe`);
        }
      } catch (error) {
        console.error('File scan error:', error);
        toast.error(`Failed to scan ${file.name}`);
      } finally {
        setScanningFile(null);
      }
    }
    
    // Reset file input
    event.target.value = '';
  };

  const readFileContent = (file) => {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      
      if (file.type.startsWith('image/')) {
        reader.onload = () => resolve(reader.result);
        reader.onerror = reject;
        reader.readAsDataURL(file);
      } else {
        reader.onload = () => resolve(reader.result);
        reader.onerror = reject;
        reader.readAsText(file);
      }
    });
  };

  const getFileType = (filename) => {
    const ext = filename.split('.').pop().toLowerCase();
    const typeMap = {
      js: 'javascript', jsx: 'javascript', ts: 'typescript', tsx: 'typescript',
      py: 'python', html: 'html', css: 'css', json: 'json',
      png: 'image', jpg: 'image', jpeg: 'image', gif: 'image', svg: 'image',
      md: 'markdown', sql: 'sql', sh: 'shell'
    };
    return typeMap[ext] || 'unknown';
  };

  const getContentType = (mimeType) => {
    if (mimeType.startsWith('image/')) return 'image';
    if (mimeType.includes('javascript') || mimeType.includes('typescript')) return 'code';
    if (mimeType.includes('python') || mimeType.includes('text/')) return 'code';
    return 'text';
  };

  const removeAttachment = (id) => {
    setAttachments(prev => prev.filter(a => a.id !== id));
  };

  // Send message
  const handleSendMessage = async () => {
    if ((!inputMessage.trim() && attachments.length === 0) || isSending) return;
    
    const userContent = inputMessage.trim();
    const userAttachments = [...attachments];
    
    // Add user message to UI immediately
    const userMessage = {
      id: `temp_${Date.now()}`,
      role: 'user',
      content: userContent,
      attachments: userAttachments.map(a => ({
        filename: a.filename,
        file_type: a.file_type,
        security_scan: a.security_scan
      })),
      timestamp: new Date().toISOString()
    };
    
    setMessages(prev => [...prev, userMessage]);
    setInputMessage('');
    setAttachments([]);
    setIsSending(true);
    
    try {
      // Save user message to database
      if (sessionId && !sessionId.startsWith('local_')) {
        await chatAPI.saveMessage(
          sessionId,
          'user',
          userContent,
          null,
          { attachments_count: userAttachments.length },
          userAttachments.map(a => ({
            filename: a.filename,
            file_type: a.file_type,
            content: a.content,
            size: a.size
          }))
        );
      }
      
      // Build context from attachments
      let fullContext = currentCode || '';
      for (const att of userAttachments) {
        if (att.content_type !== 'image') {
          fullContext += `\n\n--- File: ${att.filename} ---\n${att.content}`;
        }
      }
      
      // Get AI response
      const aiResponse = await sendAIMessage(
        selectedAgent,
        userContent + (userAttachments.length > 0 ? `\n\n[${userAttachments.length} file(s) attached]` : ''),
        fullContext,
        language,
        sessionId
      );
      
      if (aiResponse.success) {
        // Validate AI response for security
        const validation = await securityAPI.validateAIResponse(
          aiResponse.response,
          userContent
        );
        
        const aiMessage = {
          id: `ai_${Date.now()}`,
          role: 'assistant',
          agent: selectedAgent,
          content: aiResponse.response,
          timestamp: new Date().toISOString(),
          metadata: {
            model: aiResponse.model,
            tokens: aiResponse.tokens_used,
            task_type: aiResponse.task_type,
            validation: validation
          }
        };
        
        setMessages(prev => [...prev, aiMessage]);
        
        // Save AI response to database
        if (sessionId && !sessionId.startsWith('local_')) {
          await chatAPI.saveMessage(
            sessionId,
            'assistant',
            aiResponse.response,
            selectedAgent,
            aiMessage.metadata
          );
        }
        
        // Warn if validation found issues
        if (validation && !validation.valid) {
          toast.warning('AI response flagged for review', {
            description: validation.issues?.[0]?.description
          });
        }
      }
    } catch (error) {
      console.error('Send message error:', error);
      toast.error('Failed to get AI response');
      
      // Add error message
      setMessages(prev => [...prev, {
        id: `error_${Date.now()}`,
        role: 'assistant',
        agent: selectedAgent,
        content: `Sorry, I encountered an error: ${error.message}`,
        timestamp: new Date().toISOString(),
        isError: true
      }]);
    } finally {
      setIsSending(false);
    }
  };

  // Handle key press
  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  // Extract and apply code from message
  const extractCode = (content) => {
    const match = content.match(/```[\w]*\n([\s\S]*?)```/);
    return match ? match[1].trim() : null;
  };

  const handleApplyCode = (content) => {
    const code = extractCode(content);
    if (code && onApplyCode) {
      onApplyCode(code);
      toast.success('Code applied to editor');
    }
  };

  // Render security badge
  const SecurityBadge = ({ scan }) => {
    if (!scan) return null;
    
    const isOverallSafe = scan.overall_safe ?? scan.safe;
    const threatCount = scan.total_threats ?? scan.threat_count ?? 0;
    
    return (
      <div className={`flex items-center gap-1 text-xs px-2 py-0.5 rounded ${
        isOverallSafe 
          ? 'bg-green-900/30 text-green-400' 
          : 'bg-red-900/30 text-red-400'
      }`}>
        {isOverallSafe ? (
          <><CheckCircle className="h-3 w-3" /> Safe</>
        ) : (
          <><AlertTriangle className="h-3 w-3" /> {threatCount} threat(s)</>
        )}
      </div>
    );
  };

  // Render attachment preview
  const AttachmentPreview = ({ attachment, onRemove }) => (
    <div className="flex items-center gap-2 bg-slate-800 rounded-lg p-2 text-sm">
      <span className="text-lg">{FILE_ICONS[attachment.file_type] || FILE_ICONS.unknown}</span>
      <div className="flex-1 min-w-0">
        <p className="truncate text-white">{attachment.filename}</p>
        <div className="flex items-center gap-2">
          <span className="text-xs text-slate-400">
            {(attachment.size / 1024).toFixed(1)} KB
          </span>
          <SecurityBadge scan={attachment.security_scan} />
        </div>
      </div>
      <Button
        variant="ghost"
        size="sm"
        onClick={() => onRemove(attachment.id)}
        className="h-6 w-6 p-0 text-slate-400 hover:text-red-400"
      >
        <Trash2 className="h-3 w-3" />
      </Button>
    </div>
  );

  // Render message
  const MessageBubble = ({ message }) => {
    const isUser = message.role === 'user';
    const agent = message.agent ? AI_TEAM[message.agent] : null;
    const hasCode = message.content?.includes('```');
    
    return (
      <div className={`flex gap-3 ${isUser ? 'flex-row-reverse' : ''}`}>
        {/* Avatar */}
        <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${
          isUser 
            ? 'bg-blue-600' 
            : message.isError 
              ? 'bg-red-600' 
              : 'bg-gradient-to-br ' + (agent?.color || 'from-purple-600 to-pink-600')
        }`}>
          {isUser ? (
            <span className="text-xs font-bold">U</span>
          ) : (
            agent ? AGENT_ICONS[message.agent] : <Bot className="h-4 w-4" />
          )}
        </div>
        
        {/* Content */}
        <div className={`flex-1 max-w-[80%] ${isUser ? 'text-right' : ''}`}>
          {/* Header */}
          <div className={`flex items-center gap-2 mb-1 ${isUser ? 'justify-end' : ''}`}>
            <span className="text-xs font-medium text-slate-400">
              {isUser ? 'You' : agent?.name || 'AI Assistant'}
            </span>
            <span className="text-xs text-slate-500">
              {new Date(message.timestamp).toLocaleTimeString()}
            </span>
            {message.metadata?.validation && !message.metadata.validation.valid && (
              <AlertTriangle className="h-3 w-3 text-amber-400" />
            )}
          </div>
          
          {/* Message body */}
          <div className={`rounded-lg p-3 ${
            isUser 
              ? 'bg-blue-600 text-white' 
              : message.isError 
                ? 'bg-red-900/50 text-red-200 border border-red-800'
                : 'bg-slate-800 text-slate-200'
          }`}>
            <div className="whitespace-pre-wrap text-sm">{message.content}</div>
            
            {/* Attachments */}
            {message.attachments?.length > 0 && (
              <div className="mt-2 space-y-1">
                {message.attachments.map((att, idx) => (
                  <div key={idx} className="flex items-center gap-2 text-xs bg-black/20 rounded px-2 py-1">
                    <Paperclip className="h-3 w-3" />
                    <span>{att.filename}</span>
                    <SecurityBadge scan={att.security_scan} />
                  </div>
                ))}
              </div>
            )}
          </div>
          
          {/* Actions */}
          {!isUser && hasCode && (
            <div className="mt-1 flex gap-2">
              <Button
                variant="ghost"
                size="sm"
                onClick={() => handleApplyCode(message.content)}
                className="h-6 text-xs text-blue-400 hover:text-blue-300"
              >
                Apply Code
              </Button>
            </div>
          )}
          
          {/* Metadata */}
          {message.metadata?.model && (
            <div className="mt-1 text-xs text-slate-500">
              {message.metadata.model} • {message.metadata.tokens} tokens
            </div>
          )}
        </div>
      </div>
    );
  };

  return (
    <div className="flex flex-col h-full bg-slate-900 border-l border-slate-800">
      {/* Header */}
      <div className="p-3 border-b border-slate-800 bg-slate-950">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <MessageSquare className="h-4 w-4 text-purple-400" />
            <h3 className="text-sm font-semibold text-white">AI Chat</h3>
            {selectedAgent && (
              <span className="text-xs bg-slate-800 px-2 py-0.5 rounded text-slate-400">
                {AI_TEAM[selectedAgent]?.name}
              </span>
            )}
          </div>
          <div className="flex items-center gap-1">
            <Button
              variant="ghost"
              size="sm"
              onClick={() => setShowHistory(!showHistory)}
              className="h-7 w-7 p-0"
              title="Chat History"
            >
              <History className="h-4 w-4" />
            </Button>
            <Button
              variant="ghost"
              size="sm"
              onClick={createNewSession}
              className="h-7 w-7 p-0"
              title="New Chat"
            >
              <RefreshCw className="h-4 w-4" />
            </Button>
          </div>
        </div>
        
        {/* Session history dropdown */}
        {showHistory && sessions.length > 0 && (
          <div className="mt-2 bg-slate-800 rounded-lg p-2 max-h-32 overflow-y-auto">
            {sessions.map(session => (
              <button
                key={session.id}
                onClick={() => loadSession(session.id)}
                className={`w-full text-left px-2 py-1 rounded text-xs hover:bg-slate-700 ${
                  session.id === sessionId ? 'bg-slate-700 text-white' : 'text-slate-400'
                }`}
              >
                {new Date(session.created_at).toLocaleDateString()} - {session.message_count || 0} messages
              </button>
            ))}
          </div>
        )}
      </div>

      {/* Messages */}
      <ScrollArea className="flex-1 p-3">
        {isLoading ? (
          <div className="flex items-center justify-center h-full">
            <Loader2 className="h-6 w-6 animate-spin text-purple-400" />
          </div>
        ) : messages.length === 0 ? (
          <div className="text-center text-slate-500 py-8">
            <Shield className="h-8 w-8 mx-auto mb-2 opacity-50" />
            <p className="text-sm">Start a conversation</p>
            <p className="text-xs mt-1">Upload files for security scanning</p>
          </div>
        ) : (
          <div className="space-y-4">
            {messages.map(msg => (
              <MessageBubble key={msg.id} message={msg} />
            ))}
            <div ref={chatEndRef} />
          </div>
        )}
      </ScrollArea>

      {/* Attachments Preview */}
      {attachments.length > 0 && (
        <div className="px-3 py-2 border-t border-slate-800 bg-slate-950/50">
          <div className="space-y-2">
            {attachments.map(att => (
              <AttachmentPreview 
                key={att.id} 
                attachment={att} 
                onRemove={removeAttachment}
              />
            ))}
          </div>
        </div>
      )}

      {/* Scanning indicator */}
      {scanningFile && (
        <div className="px-3 py-2 bg-amber-900/20 border-t border-amber-800/50">
          <div className="flex items-center gap-2 text-amber-400 text-xs">
            <Loader2 className="h-3 w-3 animate-spin" />
            Scanning {scanningFile} for security threats...
          </div>
        </div>
      )}

      {/* Input Area */}
      <div className="p-3 border-t border-slate-800 bg-slate-950">
        <div className="flex gap-2">
          {/* File upload button */}
          <input
            ref={fileInputRef}
            type="file"
            multiple
            onChange={handleFileSelect}
            className="hidden"
            accept=".js,.jsx,.ts,.tsx,.py,.html,.css,.json,.md,.sql,.sh,.txt,.png,.jpg,.jpeg,.gif,.svg"
          />
          <Button
            variant="outline"
            size="sm"
            onClick={() => fileInputRef.current?.click()}
            disabled={isSending || scanningFile}
            className="h-9 px-3 border-slate-700"
            title="Attach files (auto-scanned for threats)"
          >
            <Paperclip className="h-4 w-4" />
          </Button>
          
          {/* Message input */}
          <Textarea
            value={inputMessage}
            onChange={(e) => setInputMessage(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Ask the AI team... (files auto-scanned)"
            className="flex-1 min-h-[36px] max-h-24 bg-slate-800 border-slate-700 text-white resize-none"
            disabled={isSending}
          />
          
          {/* Send button */}
          <Button
            onClick={handleSendMessage}
            disabled={(!inputMessage.trim() && attachments.length === 0) || isSending}
            className="h-9 px-3 bg-purple-600 hover:bg-purple-700"
          >
            {isSending ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
              <Send className="h-4 w-4" />
            )}
          </Button>
        </div>
        
        <p className="text-xs text-slate-500 mt-1">
          <Shield className="h-3 w-3 inline mr-1" />
          All uploads scanned for malware & vulnerabilities
        </p>
      </div>
    </div>
  );
};

export default PersistentChatPanel;
