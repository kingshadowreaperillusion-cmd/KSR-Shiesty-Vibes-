import React, { useState } from 'react';
import { File, Folder, FolderOpen, Plus, Trash2, Edit2, Check, X } from 'lucide-react';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { toast } from 'sonner';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from './ui/dialog';
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
  AlertDialogTrigger,
} from './ui/alert-dialog';
import { filesAPI } from '../services/aiService';

const FileTree = ({ files, activeFile, onFileSelect, projectId, onFilesChange }) => {
  const [expandedFolders, setExpandedFolders] = useState([]);
  const [isAddingFile, setIsAddingFile] = useState(false);
  const [newFileName, setNewFileName] = useState('');
  const [renamingFileId, setRenamingFileId] = useState(null);
  const [renameValue, setRenameValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);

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

  const handleAddFile = async () => {
    if (!newFileName.trim()) {
      toast.error('Please enter a file name');
      return;
    }

    // Ensure file has an extension
    let fileName = newFileName.trim();
    if (!fileName.includes('.')) {
      fileName += '.js';
    }

    setIsLoading(true);
    try {
      const result = await filesAPI.create(projectId, fileName, `// ${fileName}\n// Created in KSR Shiesty Vibes IDE\n\n`);
      if (result.success) {
        toast.success(`File "${fileName}" created!`);
        setNewFileName('');
        setIsAddingFile(false);
        if (onFilesChange) onFilesChange();
      }
    } catch (error) {
      toast.error('Failed to create file');
      console.error(error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleDelete = async (file) => {
    if (files.length <= 1) {
      toast.error('Cannot delete the last file');
      return;
    }

    setIsLoading(true);
    try {
      const result = await filesAPI.delete(projectId, file.id);
      if (result.success) {
        toast.success(`File "${file.name}" deleted`);
        if (onFilesChange) onFilesChange();
      }
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Failed to delete file');
      console.error(error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleStartRename = (file) => {
    setRenamingFileId(file.id);
    setRenameValue(file.name);
  };

  const handleRename = async (file) => {
    if (!renameValue.trim() || renameValue === file.name) {
      setRenamingFileId(null);
      return;
    }

    setIsLoading(true);
    try {
      const result = await filesAPI.rename(projectId, file.id, renameValue);
      if (result.success) {
        toast.success(`Renamed to "${renameValue}"`);
        setRenamingFileId(null);
        if (onFilesChange) onFilesChange();
      }
    } catch (error) {
      toast.error('Failed to rename file');
      console.error(error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleCancelRename = () => {
    setRenamingFileId(null);
    setRenameValue('');
  };

  const renderFile = (file, depth = 0) => {
    const isActive = activeFile?.id === file.id;
    const isFolder = file.type === 'folder';
    const isExpanded = expandedFolders.includes(file.id);
    const isRenaming = renamingFileId === file.id;

    return (
      <div key={file.id}>
        <div
          className={`flex items-center justify-between px-3 py-2 cursor-pointer hover:bg-slate-800 transition-colors group ${
            isActive ? 'bg-slate-800 text-blue-400' : 'text-slate-300'
          }`}
          style={{ paddingLeft: `${depth * 16 + 12}px` }}
          onClick={() => !isRenaming && handleFileClick(file)}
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
            
            {isRenaming ? (
              <div className="flex items-center space-x-1 flex-1" onClick={(e) => e.stopPropagation()}>
                <Input
                  value={renameValue}
                  onChange={(e) => setRenameValue(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter') handleRename(file);
                    if (e.key === 'Escape') handleCancelRename();
                  }}
                  className="h-6 text-xs bg-slate-900 border-slate-700"
                  autoFocus
                />
                <Button
                  variant="ghost"
                  size="icon"
                  className="h-5 w-5"
                  onClick={() => handleRename(file)}
                >
                  <Check className="h-3 w-3 text-green-400" />
                </Button>
                <Button
                  variant="ghost"
                  size="icon"
                  className="h-5 w-5"
                  onClick={handleCancelRename}
                >
                  <X className="h-3 w-3 text-red-400" />
                </Button>
              </div>
            ) : (
              <span className="text-sm truncate">{file.name}</span>
            )}
          </div>
          
          {!isRenaming && (
            <div className="flex items-center space-x-1 opacity-0 group-hover:opacity-100 transition-opacity">
              <Button
                variant="ghost"
                size="icon"
                className="h-6 w-6 hover:bg-slate-700"
                onClick={(e) => {
                  e.stopPropagation();
                  handleStartRename(file);
                }}
              >
                <Edit2 className="h-3 w-3" />
              </Button>
              
              <AlertDialog>
                <AlertDialogTrigger asChild>
                  <Button
                    variant="ghost"
                    size="icon"
                    className="h-6 w-6 hover:bg-slate-700 hover:text-red-400"
                    onClick={(e) => e.stopPropagation()}
                  >
                    <Trash2 className="h-3 w-3" />
                  </Button>
                </AlertDialogTrigger>
                <AlertDialogContent className="bg-slate-800 border-slate-700">
                  <AlertDialogHeader>
                    <AlertDialogTitle className="text-white">Delete File</AlertDialogTitle>
                    <AlertDialogDescription className="text-slate-400">
                      Are you sure you want to delete "{file.name}"? This action cannot be undone.
                    </AlertDialogDescription>
                  </AlertDialogHeader>
                  <AlertDialogFooter>
                    <AlertDialogCancel className="bg-slate-700 text-white hover:bg-slate-600">
                      Cancel
                    </AlertDialogCancel>
                    <AlertDialogAction
                      className="bg-red-600 hover:bg-red-700"
                      onClick={() => handleDelete(file)}
                    >
                      Delete
                    </AlertDialogAction>
                  </AlertDialogFooter>
                </AlertDialogContent>
              </AlertDialog>
            </div>
          )}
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
        
        <Dialog open={isAddingFile} onOpenChange={setIsAddingFile}>
          <DialogTrigger asChild>
            <Button
              variant="ghost"
              size="icon"
              className="h-7 w-7 hover:bg-slate-800"
            >
              <Plus className="h-4 w-4 text-slate-400" />
            </Button>
          </DialogTrigger>
          <DialogContent className="bg-slate-800 text-white border-slate-700">
            <DialogHeader>
              <DialogTitle>Create New File</DialogTitle>
              <DialogDescription className="text-slate-400">
                Enter the name for your new file (include extension)
              </DialogDescription>
            </DialogHeader>
            <div className="space-y-4 pt-4">
              <Input
                placeholder="filename.js"
                value={newFileName}
                onChange={(e) => setNewFileName(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && handleAddFile()}
                className="bg-slate-900 border-slate-700"
              />
              <div className="flex justify-end space-x-2">
                <Button
                  variant="outline"
                  onClick={() => setIsAddingFile(false)}
                  className="border-slate-600"
                >
                  Cancel
                </Button>
                <Button
                  onClick={handleAddFile}
                  disabled={isLoading || !newFileName.trim()}
                  className="bg-blue-600 hover:bg-blue-700"
                >
                  {isLoading ? 'Creating...' : 'Create File'}
                </Button>
              </div>
            </div>
          </DialogContent>
        </Dialog>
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
