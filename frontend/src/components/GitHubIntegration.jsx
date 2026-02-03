import React, { useState, useEffect } from 'react';
import { 
  Github, RefreshCw, Download, ExternalLink, Star, GitFork,
  Lock, Unlock, Check, X, Loader2, FolderGit2, Search
} from 'lucide-react';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { ScrollArea } from './ui/scroll-area';
import { Badge } from './ui/badge';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from './ui/dialog';
import { toast } from 'sonner';
import api from '../services/api';

const GitHubIntegration = ({ onProjectImported }) => {
  const [isOpen, setIsOpen] = useState(false);
  const [token, setToken] = useState(localStorage.getItem('github_token') || '');
  const [isConnected, setIsConnected] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [userInfo, setUserInfo] = useState(null);
  const [repos, setRepos] = useState([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [importingRepo, setImportingRepo] = useState(null);

  // Check connection on mount
  useEffect(() => {
    if (token) {
      checkConnection();
    }
  }, []);

  const checkConnection = async () => {
    if (!token) return;
    
    setIsLoading(true);
    try {
      const response = await api.post('/api/github/connect', { token });
      if (response.data.success) {
        setIsConnected(true);
        setUserInfo(response.data.user);
        localStorage.setItem('github_token', token);
        await loadRepos();
      }
    } catch (error) {
      console.error('GitHub connection failed:', error);
      setIsConnected(false);
      localStorage.removeItem('github_token');
    } finally {
      setIsLoading(false);
    }
  };

  const connectGitHub = async () => {
    if (!token.trim()) {
      toast.error('Please enter your GitHub token');
      return;
    }

    setIsLoading(true);
    try {
      const response = await api.post('/api/github/connect', { token });
      if (response.data.success) {
        setIsConnected(true);
        setUserInfo(response.data.user);
        localStorage.setItem('github_token', token);
        toast.success(`Connected as ${response.data.user.login}!`);
        await loadRepos();
      }
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Failed to connect');
      setIsConnected(false);
    } finally {
      setIsLoading(false);
    }
  };

  const loadRepos = async () => {
    if (!token) return;
    
    setIsLoading(true);
    try {
      const response = await api.get(`/api/github/repos?token=${encodeURIComponent(token)}`);
      if (response.data.success) {
        setRepos(response.data.repos);
      }
    } catch (error) {
      console.error('Failed to load repos:', error);
      toast.error('Failed to load repositories');
    } finally {
      setIsLoading(false);
    }
  };

  const importRepo = async (repo) => {
    setImportingRepo(repo.full_name);
    try {
      const response = await api.post('/api/github/import', {
        token,
        repo_url: repo.html_url
      });
      
      if (response.data.success) {
        toast.success(response.data.message);
        if (onProjectImported) {
          onProjectImported(response.data.project);
        }
        setIsOpen(false);
      }
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Import failed');
    } finally {
      setImportingRepo(null);
    }
  };

  const disconnect = () => {
    setIsConnected(false);
    setUserInfo(null);
    setRepos([]);
    setToken('');
    localStorage.removeItem('github_token');
    toast.success('Disconnected from GitHub');
  };

  const filteredRepos = repos.filter(repo => 
    repo.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
    repo.description?.toLowerCase().includes(searchQuery.toLowerCase())
  );

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
  };

  const getLanguageColor = (language) => {
    const colors = {
      JavaScript: '#f1e05a',
      TypeScript: '#2b7489',
      Python: '#3572A5',
      Java: '#b07219',
      HTML: '#e34c26',
      CSS: '#563d7c',
      Go: '#00ADD8',
      Rust: '#dea584',
      Ruby: '#701516',
      PHP: '#4F5D95'
    };
    return colors[language] || '#6b7280';
  };

  return (
    <Dialog open={isOpen} onOpenChange={setIsOpen}>
      <DialogTrigger asChild>
        <Button 
          variant="ghost" 
          size="sm"
          className="text-slate-300 hover:text-white"
          data-testid="github-integration-btn"
        >
          <Github className="h-4 w-4 mr-2" />
          {isConnected ? userInfo?.login : 'GitHub'}
        </Button>
      </DialogTrigger>
      
      <DialogContent className="max-w-3xl bg-slate-900 border-slate-800 text-white">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2">
            <Github className="h-5 w-5" />
            GitHub Integration
          </DialogTitle>
        </DialogHeader>

        {!isConnected ? (
          /* Connection Form */
          <div className="space-y-4 py-4">
            <div className="text-center space-y-4">
              <div className="w-16 h-16 mx-auto rounded-full bg-slate-800 flex items-center justify-center">
                <Github className="h-8 w-8" />
              </div>
              <div>
                <h3 className="text-lg font-semibold">Connect Your GitHub Account</h3>
                <p className="text-sm text-slate-400">
                  Import your repos and sync projects to GitHub
                </p>
              </div>
            </div>

            <div className="space-y-3">
              <label className="text-sm text-slate-400">
                Personal Access Token
              </label>
              <Input
                type="password"
                value={token}
                onChange={(e) => setToken(e.target.value)}
                placeholder="ghp_xxxxxxxxxxxx"
                className="bg-slate-800 border-slate-700"
                data-testid="github-token-input"
              />
              <p className="text-xs text-slate-500">
                Need a token?{' '}
                <a 
                  href="https://github.com/settings/tokens/new?scopes=repo,read:user" 
                  target="_blank" 
                  rel="noopener noreferrer"
                  className="text-blue-400 hover:underline"
                >
                  Generate one here
                </a>
                {' '}(select 'repo' scope)
              </p>
            </div>

            <Button
              onClick={connectGitHub}
              disabled={isLoading || !token.trim()}
              className="w-full bg-green-600 hover:bg-green-700"
              data-testid="github-connect-btn"
            >
              {isLoading ? (
                <Loader2 className="h-4 w-4 animate-spin mr-2" />
              ) : (
                <Github className="h-4 w-4 mr-2" />
              )}
              Connect GitHub
            </Button>
          </div>
        ) : (
          /* Connected View */
          <div className="space-y-4">
            {/* User Info */}
            <div className="flex items-center justify-between p-3 bg-slate-800 rounded-lg">
              <div className="flex items-center gap-3">
                <img 
                  src={userInfo?.avatar_url} 
                  alt={userInfo?.login}
                  className="w-10 h-10 rounded-full"
                />
                <div>
                  <p className="font-semibold">{userInfo?.name || userInfo?.login}</p>
                  <p className="text-sm text-slate-400">@{userInfo?.login}</p>
                </div>
              </div>
              <div className="flex items-center gap-2">
                <Badge variant="outline" className="text-green-400 border-green-400">
                  <Check className="h-3 w-3 mr-1" />
                  Connected
                </Badge>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={disconnect}
                  className="text-red-400 hover:text-red-300"
                >
                  <X className="h-4 w-4" />
                </Button>
              </div>
            </div>

            {/* Search and Refresh */}
            <div className="flex gap-2">
              <div className="relative flex-1">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-slate-400" />
                <Input
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  placeholder="Search repositories..."
                  className="pl-10 bg-slate-800 border-slate-700"
                  data-testid="repo-search"
                />
              </div>
              <Button
                variant="outline"
                onClick={loadRepos}
                disabled={isLoading}
                data-testid="refresh-repos-btn"
              >
                <RefreshCw className={`h-4 w-4 ${isLoading ? 'animate-spin' : ''}`} />
              </Button>
            </div>

            {/* Repos List */}
            <ScrollArea className="h-[400px]">
              <div className="space-y-2">
                {isLoading && repos.length === 0 ? (
                  <div className="flex items-center justify-center py-8">
                    <Loader2 className="h-6 w-6 animate-spin text-slate-400" />
                  </div>
                ) : filteredRepos.length === 0 ? (
                  <div className="text-center py-8 text-slate-400">
                    {searchQuery ? 'No matching repositories' : 'No repositories found'}
                  </div>
                ) : (
                  filteredRepos.map(repo => (
                    <Card 
                      key={repo.id} 
                      className="bg-slate-800/50 border-slate-700 hover:bg-slate-800 transition-colors"
                      data-testid={`repo-${repo.name}`}
                    >
                      <CardContent className="p-3">
                        <div className="flex items-start justify-between">
                          <div className="flex-1 min-w-0">
                            <div className="flex items-center gap-2">
                              <FolderGit2 className="h-4 w-4 text-slate-400 flex-shrink-0" />
                              <span className="font-medium truncate">{repo.name}</span>
                              {repo.private ? (
                                <Lock className="h-3 w-3 text-yellow-500" />
                              ) : (
                                <Unlock className="h-3 w-3 text-green-500" />
                              )}
                            </div>
                            {repo.description && (
                              <p className="text-sm text-slate-400 mt-1 truncate">
                                {repo.description}
                              </p>
                            )}
                            <div className="flex items-center gap-3 mt-2 text-xs text-slate-500">
                              {repo.language && (
                                <span className="flex items-center gap-1">
                                  <span 
                                    className="w-2 h-2 rounded-full"
                                    style={{ backgroundColor: getLanguageColor(repo.language) }}
                                  />
                                  {repo.language}
                                </span>
                              )}
                              <span className="flex items-center gap-1">
                                <Star className="h-3 w-3" />
                                {repo.stargazers_count}
                              </span>
                              <span className="flex items-center gap-1">
                                <GitFork className="h-3 w-3" />
                                {repo.forks_count}
                              </span>
                              <span>Updated {formatDate(repo.updated_at)}</span>
                            </div>
                          </div>
                          <div className="flex items-center gap-2 ml-2">
                            <Button
                              size="sm"
                              variant="ghost"
                              asChild
                            >
                              <a href={repo.html_url} target="_blank" rel="noopener noreferrer">
                                <ExternalLink className="h-4 w-4" />
                              </a>
                            </Button>
                            <Button
                              size="sm"
                              onClick={() => importRepo(repo)}
                              disabled={importingRepo === repo.full_name}
                              className="bg-blue-600 hover:bg-blue-700"
                              data-testid={`import-${repo.name}`}
                            >
                              {importingRepo === repo.full_name ? (
                                <Loader2 className="h-4 w-4 animate-spin" />
                              ) : (
                                <>
                                  <Download className="h-4 w-4 mr-1" />
                                  Import
                                </>
                              )}
                            </Button>
                          </div>
                        </div>
                      </CardContent>
                    </Card>
                  ))
                )}
              </div>
            </ScrollArea>

            {/* Stats */}
            <div className="flex items-center justify-between text-sm text-slate-400 pt-2 border-t border-slate-800">
              <span>{repos.length} repositories</span>
              <span>{userInfo?.public_repos} public repos</span>
            </div>
          </div>
        )}
      </DialogContent>
    </Dialog>
  );
};

export default GitHubIntegration;
