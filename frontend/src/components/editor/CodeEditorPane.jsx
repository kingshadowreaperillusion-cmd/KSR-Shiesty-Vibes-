import React from 'react';
import MonacoEditor from '@monaco-editor/react';
import LeviathanPanel from '../LeviathanPanel';
import AgentPanel from '../AgentPanel';
import AIAssistant from '../AIAssistant';
import Preview from '../Preview';
import { getFileLanguage } from '../../utils/languageUtils';

const CodeEditorPane = ({
  activeFile,
  code,
  onCodeChange,
  project,
  showRightPanel,
  showLeviathan,
  showAgent,
  showAI,
  showPreview,
  onApplyCode,
}) => {
  return (
    <div className="flex flex-1 overflow-hidden">
      {/* Main Editor */}
      <div className="flex-1 flex flex-col overflow-hidden">
        {/* File Tab */}
        {activeFile && (
          <div className="h-10 bg-slate-900 border-b border-slate-800 flex items-center px-4 flex-shrink-0">
            <span className="text-sm text-slate-300" data-testid="active-file-name">
              {activeFile.name}
            </span>
          </div>
        )}
        {/* Monaco Editor with X/Y scrolling */}
        <div className="flex-1 overflow-hidden" data-testid="monaco-container">
          <MonacoEditor
            height="100%"
            language={getFileLanguage(activeFile?.name || '')}
            value={code}
            onChange={onCodeChange}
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
              onApplyCode={onApplyCode}
              currentCode={code}
              language={project.language}
            />
          )}
          {showAI && <AIAssistant code={code} language={project.language} />}
          {showPreview && <Preview project={project} />}
        </div>
      )}
    </div>
  );
};

export default CodeEditorPane;
