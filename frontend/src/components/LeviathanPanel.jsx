import React, { useState, useEffect } from 'react';
import { Sparkles, Send, Copy, Check, Loader2, Brain, AlertCircle } from 'lucide-react';
import { Button } from './ui/button';
import { Textarea } from './ui/textarea';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { ScrollArea } from './ui/scroll-area';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './ui/tabs';
import { toast } from 'sonner';
import { Input } from './ui/input';
import { Label } from './ui/label';
import LeviathanClient, { LEVIATHAN_AGENTS } from '../services/leviathan';
import { AutoSaveManager } from '../utils/autosave';

const LeviathanPanel = ({ code, language }) => {
  const [apiToken, setApiToken] = useState(localStorage.getItem('leviathan_token') || '');
  const [baseUrl, setBaseUrl] = useState(localStorage.getItem('leviathan_url') || '');
  const [isConfigured, setIsConfigured] = useState(false);
  const [selectedTask, setSelectedTask] = useState('review');
  const [context, setContext] = useState('');
  const [result, setResult] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [copied, setCopied] = useState(false);
  const [activeTab, setActiveTab] = useState('config');
  const [contextAutoSave] = useState(() => new AutoSaveManager('leviathan_context'));
  const [hasSavedContext, setHasSavedContext] = useState(false);

  useEffect(() => {
    // Check if already configured from localStorage on mount
    const savedToken = localStorage.getItem('leviathan_token');
    const savedUrl = localStorage.getItem('leviathan_url');
    if (savedToken && savedUrl) {
      setIsConfigured(true);
      setActiveTab('assist');
    }
  }, []); // Only run on mount

  // Restore saved context on mount
  useEffect(() => {
    const restored = contextAutoSave.restore();
    if (restored) {
      setContext(restored.data);
      setHasSavedContext(true);
      toast.info('Restored your previous context');
    }
  }, []);

  // Auto-save context as user types
  useEffect(() => {
    if (context) {
      contextAutoSave.debouncedSave(context);
      setHasSavedContext(true);
    }
  }, [context]);

  const handleSaveConfig = () => {
    if (!apiToken || !baseUrl) {
      toast.error('Please fill in both fields');
      return;
    }
    
    // Validate URL format
    try {
      new URL(baseUrl);
    } catch (e) {
      toast.error('Please enter a valid URL (e.g., https://your-domain.com)');
      return;
    }
    
    localStorage.setItem('leviathan_token', apiToken);
    localStorage.setItem('leviathan_url', baseUrl);
    setIsConfigured(true);
    setActiveTab('assist');
    toast.success('Leviathan configured successfully!');
  };

  const handleAssist = async () => {
    if (!code) {
      toast.error('No code to analyze');
      return;
    }

    setIsLoading(true);
    setResult(null);

    try {
      const client = new LeviathanClient(apiToken, baseUrl);
      const response = await client.assist(code, language, selectedTask, context);
      setResult(response);
      
      // Clear auto-saved context after successful submission
      contextAutoSave.clear();
      setHasSavedContext(false);
      
      toast.success(`${LEVIATHAN_AGENTS[selectedTask].name} analysis complete!`);
    } catch (error) {
      console.error('Leviathan error:', error);
      toast.error(error.message || 'AI assistance failed');
      setResult({
        success: false,
        error: error.message
      });
    } finally {
      setIsLoading(false);
    }
  };

  const handleCopy = () => {
    if (result?.response) {
      navigator.clipboard.writeText(result.response);
      setCopied(true);
      toast.success('Response copied to clipboard!');
      setTimeout(() => setCopied(false), 2000);
    }
  };

  const currentAgent = LEVIATHAN_AGENTS[selectedTask];

  return (
    <div className="h-full flex flex-col bg-slate-900">
      {/* Header */}
      <div className="p-4 border-b border-slate-800">
        <div className="flex items-center justify-between mb-2">
          <div className="flex items-center space-x-2">
            <Brain className="h-5 w-5 text-purple-400" />
            <h2 className="text-lg font-semibold text-white">Leviathan AI Court</h2>
          </div>
          {isConfigured && (
            <div className="flex items-center space-x-2">
              <div className="h-2 w-2 bg-green-400 rounded-full animate-pulse" />
              <span className="text-xs text-slate-400">Connected</span>
            </div>
          )}
        </div>
        <p className="text-sm text-slate-400">KSR Shiesty Vibes AI Orchestration</p>
      </div>

      {/* Main Content */}
      <div className="flex-1 overflow-hidden">
        <Tabs value={activeTab} onValueChange={setActiveTab} className="h-full flex flex-col">
          <TabsList className="grid w-full grid-cols-2 bg-slate-950 border-b border-slate-800">
            <TabsTrigger value="config" className="data-[state=active]:bg-slate-800">
              {isConfigured ? '⚙️ Settings' : '⚙️ Configure'}
            </TabsTrigger>
            <TabsTrigger value="assist" disabled={!isConfigured} className="data-[state=active]:bg-slate-800">
              🤖 AI Assist
            </TabsTrigger>
          </TabsList>

          {/* Configuration Tab */}
          <TabsContent value="config" className="flex-1 p-4 overflow-auto">
            <div className="space-y-4">
              <div>
                <Label className="text-slate-300">Leviathan Base URL</Label>
                <Input
                  type="text"
                  placeholder="https://your-domain.com"
                  value={baseUrl}
                  onChange={(e) => setBaseUrl(e.target.value)}
                  className="bg-slate-950 border-slate-700 text-white mt-2"
                />
              </div>
              <div>
                <Label className="text-slate-300">API Token</Label>
                <Input
                  type="password"
                  placeholder="Your IDE API Token"
                  value={apiToken}
                  onChange={(e) => setApiToken(e.target.value)}
                  className="bg-slate-950 border-slate-700 text-white mt-2"
                />
              </div>
              <Button
                onClick={handleSaveConfig}
                className="w-full bg-purple-600 hover:bg-purple-700 text-white"
              >
                {isConfigured ? 'Update Configuration' : 'Connect to Leviathan'}
              </Button>

              {isConfigured && (
                <div className="mt-6 p-4 bg-slate-950 rounded-lg border border-slate-800">
                  <h3 className="text-sm font-semibold text-white mb-3">Available AI Agents:</h3>
                  <div className="space-y-2">
                    {Object.entries(LEVIATHAN_AGENTS).map(([task, agent]) => (
                      <div key={task} className="flex items-start space-x-3 p-2 bg-slate-900 rounded">
                        <span className="text-2xl">{agent.icon}</span>
                        <div className="flex-1">
                          <p className="text-sm font-medium text-white">{agent.name}</p>
                          <p className="text-xs text-slate-400">{agent.description}</p>
                          <p className="text-xs text-purple-400 mt-1">Model: {agent.model}</p>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </TabsContent>

          {/* AI Assistance Tab */}
          <TabsContent value="assist" className="flex-1 flex flex-col overflow-hidden">
            {/* Task Selection */}
            <div className="p-4 border-b border-slate-800">
              <Label className="text-slate-300 mb-2 block">Select AI Agent Task:</Label>
              <div className="grid grid-cols-2 gap-2">
                {Object.entries(LEVIATHAN_AGENTS).map(([task, agent]) => (
                  <button
                    key={task}
                    onClick={() => setSelectedTask(task)}
                    className={`p-3 rounded-lg border transition-all ${
                      selectedTask === task
                        ? 'bg-purple-600 border-purple-500 text-white'
                        : 'bg-slate-950 border-slate-700 text-slate-300 hover:border-slate-600'
                    }`}
                  >
                    <div className="flex items-center space-x-2">
                      <span className="text-xl">{agent.icon}</span>
                      <div className="text-left">
                        <p className="text-xs font-medium">{agent.name}</p>
                        <p className="text-xs opacity-70">{task}</p>
                      </div>
                    </div>
                  </button>
                ))}
              </div>
              {currentAgent && (
                <div className="mt-3 p-2 bg-slate-950 rounded text-xs text-slate-400">
                  <strong className="text-white">{currentAgent.name}</strong> - {currentAgent.description}
                </div>
              )}
            </div>

            {/* Context Input */}
            <div className="p-4 border-b border-slate-800">
              <Label className="text-slate-300 mb-2 block">Additional Context (Optional):</Label>
              <Textarea
                placeholder="e.g., 'Focus on security issues' or 'This is for production use'"
                value={context}
                onChange={(e) => setContext(e.target.value)}
                className="bg-slate-950 border-slate-700 text-white resize-none"
                rows={2}
              />
            </div>

            {/* Action Button */}
            <div className="p-4 border-b border-slate-800">
              <Button
                onClick={handleAssist}
                disabled={isLoading || !code}
                className="w-full bg-purple-600 hover:bg-purple-700 text-white"
              >
                {isLoading ? (
                  <>
                    <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                    {currentAgent.name} analyzing...
                  </>
                ) : (
                  <>
                    <Sparkles className="h-4 w-4 mr-2" />
                    Ask {currentAgent.name}
                  </>
                )}
              </Button>
            </div>

            {/* Results */}
            <ScrollArea className="flex-1 p-4">
              {result ? (
                <div className="space-y-3">
                  {result.success ? (
                    <>
                      <div className="flex items-center justify-between mb-3">
                        <div className="flex items-center space-x-2">
                          <span className="text-2xl">{currentAgent.icon}</span>
                          <div>
                            <p className="text-sm font-semibold text-white">{result.agent}</p>
                            <p className="text-xs text-slate-400">{result.model} • {result.tokensUsed} tokens</p>
                          </div>
                        </div>
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={handleCopy}
                          className="border-slate-700"
                        >
                          {copied ? <Check className="h-3 w-3" /> : <Copy className="h-3 w-3" />}
                        </Button>
                      </div>
                      <Card className="bg-slate-950 border-slate-700">
                        <CardContent className="p-4">
                          <pre className="text-sm text-slate-200 whitespace-pre-wrap">
                            {result.response}
                          </pre>
                        </CardContent>
                      </Card>
                    </>
                  ) : (
                    <Card className="bg-red-950/20 border-red-900">
                      <CardContent className="p-4 flex items-start space-x-3">
                        <AlertCircle className="h-5 w-5 text-red-400 flex-shrink-0 mt-0.5" />
                        <div>
                          <p className="text-sm font-semibold text-red-400">Error</p>
                          <p className="text-sm text-slate-300 mt-1">{result.error}</p>
                        </div>
                      </CardContent>
                    </Card>
                  )}
                </div>
              ) : (
                <div className="flex items-center justify-center h-full text-slate-500">
                  <p className="text-sm">Select a task and click "Ask" to get AI assistance</p>
                </div>
              )}
            </ScrollArea>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
};

export default LeviathanPanel;