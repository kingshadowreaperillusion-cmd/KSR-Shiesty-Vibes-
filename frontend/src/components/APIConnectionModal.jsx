import React, { useState, useEffect } from 'react';
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from './ui/dialog';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Label } from './ui/label';
import { Brain, Sparkles, ArrowRight, Check, X, ExternalLink } from 'lucide-react';
import { toast } from 'sonner';

const APIConnectionModal = ({ isOpen, onClose, onSkip }) => {
  const [apiToken, setApiToken] = useState('');
  const [baseUrl, setBaseUrl] = useState('');
  const [isConnecting, setIsConnecting] = useState(false);
  const [isConnected, setIsConnected] = useState(false);

  useEffect(() => {
    // Check if already configured
    const savedToken = localStorage.getItem('leviathan_token');
    const savedUrl = localStorage.getItem('leviathan_url');
    if (savedToken && savedUrl) {
      setApiToken(savedToken);
      setBaseUrl(savedUrl);
      setIsConnected(true);
    }
  }, [isOpen]);

  const handleConnect = async () => {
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

    setIsConnecting(true);

    // Simulate connection test (in real app, you'd verify the connection)
    await new Promise(resolve => setTimeout(resolve, 1000));

    localStorage.setItem('leviathan_token', apiToken);
    localStorage.setItem('leviathan_url', baseUrl);
    setIsConnected(true);
    setIsConnecting(false);
    toast.success('🎉 Personal API connected successfully!');
    
    // Auto-close after success
    setTimeout(() => {
      onClose();
    }, 1500);
  };

  const handleDisconnect = () => {
    localStorage.removeItem('leviathan_token');
    localStorage.removeItem('leviathan_url');
    setApiToken('');
    setBaseUrl('');
    setIsConnected(false);
    toast.info('Personal API disconnected');
  };

  const handleSkip = () => {
    localStorage.setItem('api_setup_skipped', 'true');
    onSkip();
  };

  return (
    <Dialog open={isOpen} onOpenChange={onClose}>
      <DialogContent className="bg-slate-900 border-slate-800 text-white max-w-lg">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-3 text-xl">
            <div className="p-2 bg-purple-600/20 rounded-lg">
              <Brain className="h-6 w-6 text-purple-400" />
            </div>
            Connect Your Personal AI
          </DialogTitle>
          <DialogDescription className="text-slate-400">
            Connect your own AI service (like Leviathan OS) for enhanced capabilities
          </DialogDescription>
        </DialogHeader>

        <div className="space-y-6 py-4">
          {/* Benefits Section */}
          <div className="bg-slate-800/50 rounded-lg p-4 space-y-2">
            <h4 className="text-sm font-medium text-white flex items-center gap-2">
              <Sparkles className="h-4 w-4 text-amber-400" />
              Why Connect?
            </h4>
            <ul className="text-sm text-slate-400 space-y-1">
              <li className="flex items-center gap-2">
                <Check className="h-3 w-3 text-green-400" />
                Use your own AI models & custom agents
              </li>
              <li className="flex items-center gap-2">
                <Check className="h-3 w-3 text-green-400" />
                Private & secure code analysis
              </li>
              <li className="flex items-center gap-2">
                <Check className="h-3 w-3 text-green-400" />
                Advanced orchestration capabilities
              </li>
            </ul>
          </div>

          {/* Connection Status */}
          {isConnected && (
            <div className="bg-green-900/20 border border-green-800 rounded-lg p-3 flex items-center justify-between">
              <div className="flex items-center gap-2">
                <div className="h-2 w-2 bg-green-400 rounded-full animate-pulse" />
                <span className="text-sm text-green-400">Connected to Personal API</span>
              </div>
              <Button
                variant="ghost"
                size="sm"
                onClick={handleDisconnect}
                className="text-red-400 hover:text-red-300 hover:bg-red-900/20"
              >
                <X className="h-4 w-4 mr-1" />
                Disconnect
              </Button>
            </div>
          )}

          {/* Configuration Form */}
          <div className="space-y-4">
            <div>
              <Label className="text-slate-300">API Base URL</Label>
              <Input
                type="text"
                placeholder="https://your-leviathan-server.com"
                value={baseUrl}
                onChange={(e) => setBaseUrl(e.target.value)}
                className="bg-slate-950 border-slate-700 text-white mt-2"
                disabled={isConnected}
              />
              <p className="text-xs text-slate-500 mt-1">
                The base URL of your Leviathan OS or custom AI service
              </p>
            </div>
            
            <div>
              <Label className="text-slate-300">API Token</Label>
              <Input
                type="password"
                placeholder="Your API authentication token"
                value={apiToken}
                onChange={(e) => setApiToken(e.target.value)}
                className="bg-slate-950 border-slate-700 text-white mt-2"
                disabled={isConnected}
              />
              <p className="text-xs text-slate-500 mt-1">
                Your personal API key for authentication
              </p>
            </div>
          </div>

          {/* Info Box */}
          <div className="bg-slate-800/30 rounded-lg p-3 border border-slate-700">
            <p className="text-xs text-slate-400">
              <span className="text-purple-400 font-medium">Note:</span> You can always configure this later from the Editor's "Leviathan AI" panel. The built-in AI Team is always available without any setup.
            </p>
          </div>
        </div>

        {/* Actions */}
        <div className="flex gap-3 pt-2">
          <Button
            variant="outline"
            onClick={handleSkip}
            className="flex-1 border-slate-700 text-slate-300 hover:bg-slate-800"
          >
            Skip for Now
            <ArrowRight className="h-4 w-4 ml-2" />
          </Button>
          
          {!isConnected ? (
            <Button
              onClick={handleConnect}
              disabled={isConnecting || !apiToken || !baseUrl}
              className="flex-1 bg-purple-600 hover:bg-purple-700 text-white"
            >
              {isConnecting ? (
                <>
                  <div className="h-4 w-4 border-2 border-white/30 border-t-white rounded-full animate-spin mr-2" />
                  Connecting...
                </>
              ) : (
                <>
                  <Brain className="h-4 w-4 mr-2" />
                  Connect API
                </>
              )}
            </Button>
          ) : (
            <Button
              onClick={onClose}
              className="flex-1 bg-green-600 hover:bg-green-700 text-white"
            >
              <Check className="h-4 w-4 mr-2" />
              Continue
            </Button>
          )}
        </div>
      </DialogContent>
    </Dialog>
  );
};

export default APIConnectionModal;
