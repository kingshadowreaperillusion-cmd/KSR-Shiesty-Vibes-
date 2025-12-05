import React, { useState } from 'react';
import { File, Folder, FolderOpen, Plus, Trash2, Edit2 } from 'lucide-react';
import { Button } from './ui/button';
import { toast } from 'sonner';

const FileTree = ({ files, activeFile, onFileSelect, projectName }) => {
  const [expandedFolders, setExpandedFolders] = useState([]);

  const toggleFolder = (folderId) => {
    setExpandedFolders(prev =>
      prev.includes(folderId)
        ? prev.filter(id => id !== folderId)
        : [...prev, folderId]
    );
  };

  const handleFileClick = (file) => {
    if (file.type === 'folder') {
      toggleFolder(file.id);
    } else {
      onFileSelect(file);
    }
  };

  const handleAddFile = (e) => {
    e.stopPropagation();
    toast.info('Add file feature - coming in backend integration!');
  };

  const handleDelete = (e, file) => {
    e.stopPropagation();
    toast.info('Delete file feature - coming in backend integration!');
  };

  const handleRename = (e, file) => {
    e.stopPropagation();
    toast.info('Rename file feature - coming in backend integration!');
  };

  const renderFile = (file, depth = 0) => {
    const isActive = activeFile?.id === file.id;
    const isFolder = file.type === 'folder';
    const isExpanded = expandedFolders.includes(file.id);

    return (
      <div key={file.id}>
        <div
          className={`flex items-center justify-between px-3 py-2 cursor-pointer hover:bg-slate-800 transition-colors group ${
            isActive ? 'bg-slate-800 text-blue-400' : 'text-slate-300'
          }`}
          style={{ paddingLeft: `${depth * 16 + 12}px` }}
          onClick={() => handleFileClick(file)}
        >
          <div className="flex items-center space-x-2 flex-1 min-w-0">
            {isFolder ? (
              isExpanded ? (
                <FolderOpen className="h-4 w-4 flex-shrink-0 text-blue-400" />
              ) : (
                <Folder className="h-4 w-4 flex-shrink-0 text-blue-400" />
              )
            ) : (
              <File className="h-4 w-4 flex-shrink-0" />
            )}
            <span className="text-sm truncate">{file.name}</span>
          </div>
          <div className="flex items-center space-x-1 opacity-0 group-hover:opacity-100 transition-opacity">
            <Button
              variant="ghost"
              size="icon"
              className="h-6 w-6 hover:bg-slate-700"
              onClick={(e) => handleRename(e, file)}
            >
              <Edit2 className="h-3 w-3" />
            </Button>
            <Button
              variant="ghost"
              size="icon"
              className="h-6 w-6 hover:bg-slate-700 hover:text-red-400"
              onClick={(e) => handleDelete(e, file)}
            >
              <Trash2 className="h-3 w-3" />
            </Button>
          </div>
        </div>
        {isFolder && isExpanded && file.children && (
          <div>
            {file.children.map(child => renderFile(child, depth + 1))}
          </div>
        )}
      </div>
    );
  };

  return (
    <div className="h-full flex flex-col">
      <div className="p-3 border-b border-slate-800 flex items-center justify-between">
        <span className="text-sm font-semibold text-slate-300">Files</span>
        <Button
          variant="ghost"
          size="icon"
          className="h-7 w-7 hover:bg-slate-800"
          onClick={handleAddFile}
        >
          <Plus className="h-4 w-4 text-slate-400" />
        </Button>
      </div>
      <div className="flex-1 overflow-y-auto">
        <div className="py-2">
          {files.map(file => renderFile(file))}
        </div>
      </div>
    </div>
  );
};

export default FileTree;