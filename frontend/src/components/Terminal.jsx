import React, { useRef, useEffect } from 'react';
import { Terminal as TerminalIcon, X } from 'lucide-react';
import { Button } from './ui/button';

const Terminal = ({ output, isRunning }) => {
  const terminalRef = useRef(null);

  useEffect(() => {
    if (terminalRef.current) {
      terminalRef.current.scrollTop = terminalRef.current.scrollHeight;
    }
  }, [output]);

  return (
    <div className="h-full flex flex-col bg-slate-950">
      <div className="h-10 bg-slate-900 border-t border-slate-800 flex items-center justify-between px-4">
        <div className="flex items-center space-x-2">
          <TerminalIcon className="h-4 w-4 text-slate-400" />
          <span className="text-sm text-slate-300 font-medium">Console</span>
        </div>
        <Button variant="ghost" size="icon" className="h-6 w-6 hover:bg-slate-800">
          <X className="h-3 w-3 text-slate-400" />
        </Button>
      </div>
      <div
        ref={terminalRef}
        className="flex-1 p-4 overflow-y-auto font-mono text-sm"
      >
        {isRunning ? (
          <div className="flex items-center space-x-2 text-blue-400">
            <div className="animate-spin h-4 w-4 border-2 border-blue-400 border-t-transparent rounded-full" />
            <span>Running...</span>
          </div>
        ) : output ? (
          <pre className="text-green-400 whitespace-pre-wrap">{output}</pre>
        ) : (
          <p className="text-slate-500">Click "Run" to see output here...</p>
        )}
      </div>
    </div>
  );
};

export default Terminal;