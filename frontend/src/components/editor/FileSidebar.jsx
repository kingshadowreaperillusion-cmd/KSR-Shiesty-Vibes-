import React from 'react';
import { Folder, PanelLeftClose, PanelLeftOpen } from 'lucide-react';
import FileTree from '../FileTree';

const FileSidebar = ({
  files,
  activeFile,
  onFileSelect,
  projectId,
  onFilesChange,
  collapsed,
  onToggleCollapse,
}) => {
  return (
    <div 
      className={`${collapsed ? 'w-12' : 'w-64'} bg-slate-900 border-r border-slate-800 flex flex-col transition-all duration-300 flex-shrink-0 min-h-0`}
      data-testid="file-sidebar"
      style={{ WebkitOverflowScrolling: 'touch' }}
    >
      {/* Collapse Toggle */}
      <button
        onClick={onToggleCollapse}
        className="h-10 flex items-center justify-center border-b border-slate-800 hover:bg-slate-800 transition-colors gap-2 flex-shrink-0"
        title={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
        data-testid="sidebar-toggle"
      >
        {collapsed ? (
          <PanelLeftOpen className="h-4 w-4 text-slate-400" />
        ) : (
          <>
            <Folder className="h-4 w-4 text-slate-400" />
            <span className="text-xs text-slate-400 flex-1 text-left">Files</span>
            <PanelLeftClose className="h-4 w-4 text-slate-400" />
          </>
        )}
      </button>
      
      {/* File Tree Content - X & Y Scrollable */}
      <div 
        className={`flex-1 overflow-auto min-h-0 ${collapsed ? 'hidden' : ''}`}
        style={{ WebkitOverflowScrolling: 'touch', overscrollBehavior: 'contain' }}
      >
        <FileTree
          files={files}
          activeFile={activeFile}
          onFileSelect={onFileSelect}
          projectId={projectId}
          onFilesChange={onFilesChange}
        />
      </div>
      
      {/* Collapsed Icons */}
      {collapsed && (
        <div 
          className="flex-1 flex flex-col items-center py-2 space-y-2 overflow-y-auto min-h-0"
          style={{ WebkitOverflowScrolling: 'touch' }}
        >
          {files.slice(0, 10).map((file, i) => (
            <button
              key={file.id || i}
              onClick={() => onFileSelect(file)}
              className={`w-8 h-8 rounded flex items-center justify-center text-xs hover:bg-slate-800 transition-colors ${
                activeFile?.id === file.id ? 'bg-slate-800 text-blue-400' : 'text-slate-400'
              }`}
              title={file.name}
              data-testid={`file-icon-${file.name}`}
            >
              {file.name.split('.')[0].slice(0, 2).toUpperCase()}
            </button>
          ))}
        </div>
      )}
    </div>
  );
};

export default FileSidebar;
