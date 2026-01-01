import React, { useRef, useEffect, useState } from 'react';
import { Terminal as TerminalIcon, X, Maximize2, Minimize2, Copy, Trash2, Check } from 'lucide-react';
import { Button } from './ui/button';
import { toast } from 'sonner';

const Terminal = ({ output, isRunning, error }) => {
  const terminalRef = useRef(null);
  const [isExpanded, setIsExpanded] = useState(false);
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    if (terminalRef.current) {
      terminalRef.current.scrollTop = terminalRef.current.scrollHeight;
    }
  }, [output]);

  const handleCopy = () => {
    if (output) {
      navigator.clipboard.writeText(output);
      setCopied(true);
      toast.success('Output copied!');
      setTimeout(() => setCopied(false), 2000);
    }
  };

  const handleClear = () => {
    // This would need to be connected to parent state
    toast.info('Clear terminal');
  };

  const formatOutput = (text) => {
    if (!text) return null;
    
    // Split into lines and format
    return text.split('\n').map((line, i) => {
      // Detect error lines
      if (line.toLowerCase().includes('error') || line.toLowerCase().includes('exception')) {
        return <div key={i} className="text-red-400">{line}</div>;
      }
      // Detect warning lines
      if (line.toLowerCase().includes('warning') || line.toLowerCase().includes('warn')) {
        return <div key={i} className="text-yellow-400">{line}</div>;
      }
      // Detect success/info lines
      if (line.toLowerCase().includes('success') || line.includes('✅')) {
        return <div key={i} className="text-green-400">{line}</div>;
      }
      // Default
      return <div key={i} className="text-green-400">{line}</div>;
    });
  };

  return (
    <div className={`flex flex-col bg-slate-950 ${isExpanded ? 'h-96' : 'h-full'}`}>
      {/* Header */}
      <div className="h-10 bg-slate-900 border-t border-slate-800 flex items-center justify-between px-4">
        <div className="flex items-center space-x-2">
          <TerminalIcon className="h-4 w-4 text-slate-400" />
          <span className="text-sm text-slate-300 font-medium">Console</span>
          {isRunning && (
            <div className="flex items-center space-x-1 text-xs text-blue-400">
              <div className="animate-pulse h-2 w-2 bg-blue-400 rounded-full" />
              <span>Running...</span>
            </div>
          )}
        </div>
        <div className="flex items-center space-x-1">
          <Button 
            variant="ghost" 
            size="icon" 
            className="h-6 w-6 hover:bg-slate-800"
            onClick={handleCopy}
            disabled={!output}
          >
            {copied ? (
              <Check className="h-3 w-3 text-green-400" />
            ) : (
              <Copy className="h-3 w-3 text-slate-400" />
            )}
          </Button>
          <Button 
            variant="ghost" 
            size="icon" 
            className="h-6 w-6 hover:bg-slate-800"
            onClick={() => setIsExpanded(!isExpanded)}
          >
            {isExpanded ? (
              <Minimize2 className="h-3 w-3 text-slate-400" />
            ) : (
              <Maximize2 className="h-3 w-3 text-slate-400" />
            )}
          </Button>
        </div>
      </div>
      
      {/* Terminal Content */}
      <div
        ref={terminalRef}
        className="flex-1 p-4 overflow-y-auto font-mono text-sm"
      >
        {isRunning ? (
          <div className="flex items-center space-x-2 text-blue-400">
            <div className="animate-spin h-4 w-4 border-2 border-blue-400 border-t-transparent rounded-full" />
            <span>Executing code...</span>
          </div>
        ) : output ? (
          <div className="space-y-0">
            {/* Header */}
            <div className="text-slate-500 mb-2 pb-2 border-b border-slate-800 text-xs">
              $ KSR Shiesty Vibes IDE - Output
            </div>
            {/* Output */}
            <pre className="whitespace-pre-wrap">{formatOutput(output)}</pre>
            {/* Footer */}
            <div className="text-slate-600 mt-4 pt-2 border-t border-slate-800 text-xs">
              Process completed {error ? 'with errors' : 'successfully'}
            </div>
          </div>
        ) : (
          <div className="h-full flex flex-col items-center justify-center text-slate-500">
            <TerminalIcon className="h-8 w-8 mb-2 opacity-50" />
            <p>Click "Run" to execute your code</p>
            <p className="text-xs mt-1">Output will appear here</p>
          </div>
        )}
      </div>
      
      {/* Status Bar */}
      <div className="h-6 bg-slate-900/50 border-t border-slate-800 flex items-center px-4 text-xs text-slate-500">
        <span>KSR Shiesty Vibes IDE</span>
        <span className="mx-2">•</span>
        <span>{output ? `${output.split('\n').length} lines` : 'Ready'}</span>
      </div>
    </div>
  );
};

export default Terminal;
