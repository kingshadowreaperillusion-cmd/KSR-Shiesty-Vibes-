import React from 'react';
import { Terminal as TerminalIcon, Loader2, ChevronDown, ChevronUp } from 'lucide-react';

const ConsolePanel = ({
  output,
  isRunning,
  collapsed,
  onToggleCollapse,
}) => {
  return (
    <div 
      className={`${collapsed ? 'h-10' : 'h-48'} border-t border-slate-800 bg-slate-950 flex flex-col transition-all duration-300 flex-shrink-0`}
      data-testid="console-panel"
    >
      {/* Console Header with Collapse Toggle */}
      <button
        onClick={onToggleCollapse}
        className="h-10 flex items-center justify-between px-4 hover:bg-slate-900 transition-colors flex-shrink-0"
        data-testid="console-toggle"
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
        {collapsed ? (
          <ChevronUp className="h-4 w-4 text-slate-400" />
        ) : (
          <ChevronDown className="h-4 w-4 text-slate-400" />
        )}
      </button>
      
      {/* Console Content - X & Y Scrollable */}
      {!collapsed && (
        <div 
          className="flex-1 overflow-auto p-4 font-mono text-sm min-h-0" 
          data-testid="console-output"
          style={{ WebkitOverflowScrolling: 'touch', overscrollBehavior: 'contain' }}
        >
          {isRunning ? (
            <div className="flex items-center gap-2 text-blue-400">
              <Loader2 className="h-4 w-4 animate-spin" />
              <span>Executing code...</span>
            </div>
          ) : output ? (
            <pre className="text-green-400 whitespace-pre-wrap overflow-x-auto">{output}</pre>
          ) : (
            <div className="text-slate-500 flex items-center gap-2">
              <TerminalIcon className="h-4 w-4" />
              <span>Click &quot;Run&quot; to execute your code</span>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default ConsolePanel;
