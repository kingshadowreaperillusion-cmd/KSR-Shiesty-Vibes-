import React, { useState, useEffect } from 'react';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger, DialogDescription } from './ui/dialog';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Label } from './ui/label';
import { Card, CardContent } from './ui/card';
import { Github, Upload, Download, Check, AlertCircle, Loader2, Settings } from 'lucide-react';
import { toast } from 'sonner';
import { ScrollArea } from './ui/scroll-area';

const GitHubSync = ({ project, onSync }) => {
  const [open, setOpen] = useState(false);
  const [githubToken, setGithubToken] = useState(localStorage.getItem('github_token') || '');
  const [repoUrl, setRepoUrl] = useState(localStorage.getItem(`github_repo_${project?.id}`) || '');
  const [isConfigured, setIsConfigured] = useState(false);
  const [syncing, setSyncing] = useState(false);
  const [verifying, setVerifying] = useState(false);
  const [lastSync, setLastSync] = useState(localStorage.getItem(`last_sync_${project?.id}`) || null);
  const [activeTab, setActiveTab] = useState('setup');

  useEffect(() => {
    if (githubToken && repoUrl) {
      setIsConfigured(true);
      setActiveTab('sync');
    }
  }, [githubToken, repoUrl]);

  const handleSaveConfig = async () => {
    if (!githubToken || !repoUrl) {
      toast.error('Please fill in both fields');
      return;
    }

    // Validate GitHub repo URL format
    const repoPattern = /^https:\/\/github\.com\/[\w-]+\/[\w-]+(\.git)?$/;
    if (!repoPattern.test(repoUrl.replace(/\.git$/, ''))) {
      toast.error('Invalid GitHub URL. Format: https://github.com/username/repo');
      return;
    }
    
    setVerifying(true);
    
    // Verify token with backend
    try {
      const authToken = localStorage.getItem('token');
      const response = await fetch(`${process.env.REACT_APP_BACKEND_URL}/api/github/verify`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${authToken}`
        },
        body: JSON.stringify({ token: githubToken })
      });
      
      const result = await response.json();
      
      if (!result.valid) {
        toast.error('Invalid GitHub token', {
          description: 'Please check your Personal Access Token has "repo" permissions'
        });
        setVerifying(false);
        return;
      }
    } catch (error) {
      console.error('Token verification error:', error);
      // Continue anyway if verification fails (might be network issue)
    }
    
    setVerifying(false);

    localStorage.setItem('github_token', githubToken);
    localStorage.setItem(`github_repo_${project.id}`, repoUrl);
    setIsConfigured(true);
    setActiveTab('sync');
    toast.success('GitHub configured successfully!');
  };

  const handlePushToGitHub = async () => {
    setSyncing(true);
    
    try {
      // Extract owner and repo from URL
      const match = repoUrl.match(/github\.com\/(.*?)\/(.*?)(\.git)?$/);
      if (!match) {
        throw new Error('Invalid GitHub URL');
      }
      
      const [, owner, repo] = match;
      
      // Get auth token
      const authToken = localStorage.getItem('token');
      if (!authToken) {
        throw new Error('Not authenticated. Please log in again.');
      }
      
      // Call backend API to push to GitHub
      const response = await fetch(`${process.env.REACT_APP_BACKEND_URL}/api/github/push`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${authToken}`
        },
        body: JSON.stringify({
          project_id: project.id,
          repo_url: repoUrl,
          token: githubToken,
          commit_message: `Update ${project.name} - ${new Date().toLocaleString()}`
        })
      });
      
      const result = await response.json();
      
      if (!response.ok || !result.success) {
        throw new Error(result.message || result.detail || 'Failed to push to GitHub');
      }
      
      const syncTime = new Date().toISOString();
      localStorage.setItem(`last_sync_${project.id}`, syncTime);
      setLastSync(syncTime);
      
      toast.success(`Project pushed to ${owner}/${repo}!`, {
        description: `${result.synced_files?.length || 0} files backed up to GitHub`
      });
      
      if (onSync) onSync();
      
    } catch (error) {
      console.error('GitHub sync error:', error);
      toast.error('Failed to push to GitHub', {
        description: error.message
      });
    } finally {
      setSyncing(false);
    }
  };

  const handlePullFromGitHub = async () => {
    setSyncing(true);
    
    try {
      // Get auth token
      const authToken = localStorage.getItem('token');
      if (!authToken) {
        throw new Error('Not authenticated. Please log in again.');
      }
      
      // Call backend API to pull from GitHub
      const response = await fetch(`${process.env.REACT_APP_BACKEND_URL}/api/github/pull`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${authToken}`
        },
        body: JSON.stringify({
          project_id: project.id,
          repo_url: repoUrl,
          token: githubToken
        })
      });
      
      const result = await response.json();
      
      if (!response.ok || !result.success) {
        throw new Error(result.message || result.detail || 'Failed to pull from GitHub');
      }
      
      toast.success('Files pulled from GitHub!', {
        description: `${result.files_count || 0} files imported. Refresh to see changes.`
      });
      
      if (onSync) onSync();
      
    } catch (error) {
      console.error('GitHub pull error:', error);
      toast.error('Failed to pull from GitHub', {
        description: error.message
      });
    } finally {
      setSyncing(false);
    }
  };

  const formatSyncTime = (isoString) => {
    if (!isoString) return 'Never';
    const date = new Date(isoString);
    const now = new Date();
    const diffMs = now - date;
    const diffMins = Math.floor(diffMs / 60000);
    
    if (diffMins < 1) return 'Just now';
    if (diffMins < 60) return `${diffMins} minute${diffMins > 1 ? 's' : ''} ago`;
    
    const diffHours = Math.floor(diffMins / 60);
    if (diffHours < 24) return `${diffHours} hour${diffHours > 1 ? 's' : ''} ago`;
    
    const diffDays = Math.floor(diffHours / 24);
    return `${diffDays} day${diffDays > 1 ? 's' : ''} ago`;
  };

  if (!project) return null;

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button
          variant="ghost"
          size="sm"
          className="text-slate-400 hover:text-white"
        >
          <Github className="h-4 w-4 mr-2" />
          GitHub
          {isConfigured && lastSync && (
            <Check className="h-3 w-3 ml-2 text-green-400" />
          )}
        </Button>
      </DialogTrigger>
      <DialogContent className="max-w-2xl bg-slate-900 border-slate-700">
        <DialogHeader>
          <DialogTitle className="text-white flex items-center gap-2">
            <Github className="h-5 w-5" />
            GitHub Sync
          </DialogTitle>
          <DialogDescription className="text-slate-400">
            Backup your project to GitHub for version control and collaboration
          </DialogDescription>
        </DialogHeader>

        <div className="space-y-4">
          {/* Setup Tab */}
          {!isConfigured || activeTab === 'setup' ? (
            <div className="space-y-4">
              <Card className="bg-slate-950 border-slate-700">
                <CardContent className="p-4">
                  <div className="space-y-4">
                    <div>
                      <Label className="text-slate-300">GitHub Personal Access Token</Label>
                      <Input
                        type="password"
                        placeholder="ghp_xxxxxxxxxxxxxxxxxxxx"
                        value={githubToken}
                        onChange={(e) => setGithubToken(e.target.value)}
                        className="bg-slate-900 border-slate-700 text-white mt-2"
                      />
                      <p className="text-xs text-slate-500 mt-1">
                        <a href="https://github.com/settings/tokens/new" target="_blank" rel="noopener noreferrer" className="text-blue-400 hover:underline">
                          Create a token
                        </a> with 'repo' permissions
                      </p>
                    </div>

                    <div>
                      <Label className="text-slate-300">GitHub Repository URL</Label>
                      <Input
                        type="text"
                        placeholder="https://github.com/username/repo"
                        value={repoUrl}
                        onChange={(e) => setRepoUrl(e.target.value)}
                        className="bg-slate-900 border-slate-700 text-white mt-2"
                      />
                      <p className="text-xs text-slate-500 mt-1">
                        The repository must already exist on GitHub
                      </p>
                    </div>

                    <Button
                      onClick={handleSaveConfig}
                      disabled={verifying}
                      className="w-full bg-green-600 hover:bg-green-700 text-white"
                    >
                      {verifying ? (
                        <>
                          <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                          Verifying...
                        </>
                      ) : (
                        <>
                          <Settings className="h-4 w-4 mr-2" />
                          Configure GitHub
                        </>
                      )}
                    </Button>
                  </div>
                </CardContent>
              </Card>

              <Card className="bg-blue-950/20 border-blue-900/30">
                <CardContent className="p-4">
                  <div className="flex items-start gap-3">
                    <AlertCircle className="h-5 w-5 text-blue-400 flex-shrink-0 mt-0.5" />
                    <div className="text-sm text-slate-300">
                      <p className="font-semibold text-blue-400 mb-1">How to Setup:</p>
                      <ol className="list-decimal list-inside space-y-1 text-xs">
                        <li>Go to <a href="https://github.com/new" target="_blank" rel="noopener noreferrer" className="text-blue-400 hover:underline">github.com/new</a> and create a repository</li>
                        <li>Generate a <a href="https://github.com/settings/tokens/new" target="_blank" rel="noopener noreferrer" className="text-blue-400 hover:underline">Personal Access Token</a> with 'repo' scope</li>
                        <li>Paste the token and repository URL above</li>
                        <li>Click "Configure GitHub"</li>
                      </ol>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </div>
          ) : (
            /* Sync Tab */
            <div className="space-y-4">
              <Card className="bg-slate-950 border-slate-700">
                <CardContent className="p-4">
                  <div className="space-y-3">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm font-semibold text-white">Repository</p>
                        <p className="text-xs text-slate-400 mt-1">{repoUrl}</p>
                      </div>
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={() => setActiveTab('setup')}
                        className="border-slate-700"
                      >
                        <Settings className="h-3 w-3 mr-1" />
                        Change
                      </Button>
                    </div>

                    <div className="pt-3 border-t border-slate-800">
                      <div className="flex items-center justify-between text-sm">
                        <span className="text-slate-400">Last sync:</span>
                        <span className="text-slate-300">{formatSyncTime(lastSync)}</span>
                      </div>
                      <div className="flex items-center justify-between text-sm mt-2">
                        <span className="text-slate-400">Files to sync:</span>
                        <span className="text-slate-300">{project.files.length} files</span>
                      </div>
                    </div>
                  </div>
                </CardContent>
              </Card>

              <div className="grid grid-cols-2 gap-3">
                <Button
                  onClick={handlePushToGitHub}
                  disabled={syncing}
                  className="bg-green-600 hover:bg-green-700 text-white"
                >
                  {syncing ? (
                    <>
                      <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                      Pushing...
                    </>
                  ) : (
                    <>
                      <Upload className="h-4 w-4 mr-2" />
                      Push to GitHub
                    </>
                  )}
                </Button>

                <Button
                  onClick={handlePullFromGitHub}
                  disabled={syncing}
                  variant="outline"
                  className="border-slate-700 hover:bg-slate-800"
                >
                  <Download className="h-4 w-4 mr-2" />
                  Pull from GitHub
                </Button>
              </div>

              <Card className="bg-slate-950 border-slate-700">
                <CardContent className="p-4">
                  <p className="text-sm font-semibold text-white mb-2">Files to be synced:</p>
                  <ScrollArea className="h-32">
                    <div className="space-y-1">
                      {project.files.map((file, idx) => (
                        <div key={idx} className="flex items-center gap-2 text-xs text-slate-400 py-1">
                          <Check className="h-3 w-3 text-green-400" />
                          <span>{file.name}</span>
                        </div>
                      ))}
                      <div className="flex items-center gap-2 text-xs text-slate-400 py-1">
                        <Check className="h-3 w-3 text-green-400" />
                        <span>README.md (auto-generated)</span>
                      </div>
                    </div>
                  </ScrollArea>
                </CardContent>
              </Card>

              <Card className="bg-yellow-950/20 border-yellow-900/30">
                <CardContent className="p-3">
                  <div className="flex items-start gap-2">
                    <AlertCircle className="h-4 w-4 text-yellow-400 flex-shrink-0 mt-0.5" />
                    <p className="text-xs text-slate-400">
                      <strong className="text-yellow-400">Note:</strong> Push creates a commit with all your files. Make sure your repository exists on GitHub before pushing.
                    </p>
                  </div>
                </CardContent>
              </Card>
            </div>
          )}
        </div>
      </DialogContent>
    </Dialog>
  );
};

export default GitHubSync;