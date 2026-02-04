import React, { useState, useEffect, useCallback } from 'react';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from './ui/dialog';
import { Button } from './ui/button';
import { Card, CardContent } from './ui/card';
import { FileText, Trash2, Clock, AlertCircle } from 'lucide-react';
import { AutoSaveManager } from '../utils/autosave';
import { toast } from 'sonner';
import { ScrollArea } from './ui/scroll-area';

const DraftsManager = ({ onRestore }) => {
  const [open, setOpen] = useState(false);
  const [drafts, setDrafts] = useState([]);

  const loadDrafts = useCallback(() => {
    const allDrafts = AutoSaveManager.getAllSaved();
    setDrafts(allDrafts);
  }, []);

  useEffect(() => {
    if (open) {
      loadDrafts();
    }
  }, [open, loadDrafts]);

  const handleRestore = (draft) => {
    if (onRestore) {
      onRestore(draft);
    }
    toast.success('Draft restored!');
    setOpen(false);
  };

  const handleDelete = (key) => {
    const manager = new AutoSaveManager(key);
    manager.clear();
    loadDrafts();
    toast.success('Draft deleted');
  };

  const handleClearAll = () => {
    const count = AutoSaveManager.clearAll();
    loadDrafts();
    toast.success(`Cleared ${count} draft${count !== 1 ? 's' : ''}`);
  };

  const formatAge = (ageInDays) => {
    if (ageInDays < 1/24) {
      return `${Math.round(ageInDays * 24 * 60)} minutes ago`;
    } else if (ageInDays < 1) {
      return `${Math.round(ageInDays * 24)} hours ago`;
    } else {
      return `${Math.round(ageInDays)} days ago`;
    }
  };

  const getDraftTitle = (key) => {
    const titles = {
      'ai_agent_prompt': 'AI Agent Prompt',
      'leviathan_prompt': 'Leviathan AI Prompt',
      'leviathan_context': 'Leviathan Context',
      'code_editor': 'Code Editor Content'
    };
    return titles[key] || key;
  };

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button
          variant="ghost"
          size="sm"
          className="text-slate-400 hover:text-white"
        >
          <FileText className="h-4 w-4 mr-2" />
          Drafts {drafts.length > 0 && `(${drafts.length})`}
        </Button>
      </DialogTrigger>
      <DialogContent className="max-w-3xl bg-slate-900 border-slate-700">
        <DialogHeader>
          <div className="flex items-center justify-between">
            <DialogTitle className="text-white">Saved Drafts</DialogTitle>
            {drafts.length > 0 && (
              <Button
                variant="outline"
                size="sm"
                onClick={handleClearAll}
                className="border-red-700 text-red-400 hover:bg-red-950"
              >
                <Trash2 className="h-3 w-3 mr-2" />
                Clear All
              </Button>
            )}
          </div>
        </DialogHeader>

        <ScrollArea className="max-h-[500px]">
          {drafts.length === 0 ? (
            <div className="flex flex-col items-center justify-center py-12 text-slate-500">
              <FileText className="h-12 w-12 mb-3 opacity-50" />
              <p>No saved drafts</p>
              <p className="text-xs mt-1">Your prompts are auto-saved as you type</p>
            </div>
          ) : (
            <div className="space-y-3">
              {drafts.map((draft) => (
                <Card key={draft.key} className="bg-slate-950 border-slate-700">
                  <CardContent className="p-4">
                    <div className="flex items-start justify-between gap-4">
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center gap-2 mb-2">
                          <FileText className="h-4 w-4 text-blue-400 flex-shrink-0" />
                          <h3 className="text-sm font-semibold text-white">
                            {getDraftTitle(draft.key)}
                          </h3>
                        </div>
                        <div className="bg-slate-900 rounded p-3 mb-2">
                          <p className="text-sm text-slate-300 line-clamp-3">
                            {typeof draft.data === 'string' 
                              ? draft.data 
                              : JSON.stringify(draft.data).substring(0, 200)
                            }
                          </p>
                        </div>
                        <div className="flex items-center gap-2 text-xs text-slate-500">
                          <Clock className="h-3 w-3" />
                          <span>Saved {formatAge(draft.ageInDays)}</span>
                        </div>
                      </div>
                      <div className="flex flex-col gap-2">
                        <Button
                          size="sm"
                          onClick={() => handleRestore(draft)}
                          className="bg-blue-600 hover:bg-blue-700"
                        >
                          Restore
                        </Button>
                        <Button
                          size="sm"
                          variant="outline"
                          onClick={() => handleDelete(draft.key)}
                          className="border-slate-700 hover:bg-slate-800"
                        >
                          <Trash2 className="h-3 w-3" />
                        </Button>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          )}
        </ScrollArea>

        <div className="mt-4 p-3 bg-blue-950/20 border border-blue-900/30 rounded-lg">
          <div className="flex items-start gap-2">
            <AlertCircle className="h-4 w-4 text-blue-400 flex-shrink-0 mt-0.5" />
            <div className="text-xs text-slate-400">
              <p className="font-medium text-blue-400 mb-1">Auto-save Protection</p>
              <p>Your prompts are automatically saved every 2 seconds. Drafts are kept for 7 days.</p>
            </div>
          </div>
        </div>
      </DialogContent>
    </Dialog>
  );
};

export default DraftsManager;