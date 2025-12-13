import React, { useState, useEffect } from 'react';
import { Sparkles, Send, Copy, Check, Loader2, Brain, Code, RotateCcw } from 'lucide-react';
import { Button } from './ui/button';
import { Textarea } from './ui/textarea';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { ScrollArea } from './ui/scroll-area';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './ui/tabs';
import { toast } from 'sonner';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './ui/select';
import { mockAIProviders } from '../mock';
import { AutoSaveManager } from '../utils/autosave';

const AgentPanel = ({ onApplyCode, currentCode, language }) => {
  const [prompt, setPrompt] = useState('');
  const [thinking, setThinking] = useState('');
  const [generatedCode, setGeneratedCode] = useState('');
  const [isGenerating, setIsGenerating] = useState(false);
  const [selectedProvider, setSelectedProvider] = useState('openai');
  const [copied, setCopied] = useState(false);
  const [activeTab, setActiveTab] = useState('input');
  const [autoSave] = useState(() => new AutoSaveManager('ai_agent_prompt'));
  const [hasSavedDraft, setHasSavedDraft] = useState(false);

  // Restore saved prompt on mount
  useEffect(() => {
    const restored = autoSave.restore();
    if (restored) {
      setPrompt(restored.data);
      setHasSavedDraft(true);
      toast.info('Restored your previous prompt', {
        duration: 3000,
        action: {
          label: 'Clear',
          onClick: () => {
            setPrompt('');
            autoSave.clear();
            setHasSavedDraft(false);
          }
        }
      });
    }
  }, []);

  // Auto-save prompt as user types
  useEffect(() => {
    if (prompt) {
      autoSave.debouncedSave(prompt);
      setHasSavedDraft(true);
    }
  }, [prompt]);

  const handleGenerate = async () => {
    if (!prompt.trim()) {
      toast.error('Please enter a prompt');
      return;
    }

    setIsGenerating(true);
    setActiveTab('thinking');
    setThinking('');
    setGeneratedCode('');

    // Simulate AI thinking process
    const thinkingSteps = [
      '🧠 Analyzing your request...',
      '📋 Understanding the requirements...',
      '🔍 Reviewing current code context...',
      '💡 Planning the implementation...',
      '⚡ Generating optimized code...',
      '✅ Finalizing the solution...'
    ];

    for (let i = 0; i < thinkingSteps.length; i++) {
      await new Promise(resolve => setTimeout(resolve, 800));
      setThinking(prev => prev + thinkingSteps[i] + '\n\n');
    }

    // Simulate code generation
    await new Promise(resolve => setTimeout(resolve, 1000));
    
    const mockCode = generateMockCode(prompt, language);
    setGeneratedCode(mockCode);
    setActiveTab('output');
    setIsGenerating(false);
    
    // Clear autosave after successful generation
    autoSave.clear();
    setHasSavedDraft(false);
    
    toast.success('Code generated successfully!');
  };

  const generateMockCode = (userPrompt, lang) => {
    const templates = {
      javascript: `// Generated code based on: "${userPrompt}"

function handleUserRequest() {
  // TODO: Implement the requested functionality
  console.log('Processing request...');
  
  // Your implementation here
  const result = processData();
  
  return result;
}

function processData() {
  // Processing logic
  return { success: true, data: [] };
}

// Execute
handleUserRequest();`,
      python: `# Generated code based on: "${userPrompt}"

def handle_user_request():
    """Process the user's request"""
    print('Processing request...')
    
    # Your implementation here
    result = process_data()
    
    return result

def process_data():
    """Processing logic"""
    return {'success': True, 'data': []}

# Execute
if __name__ == '__main__':
    handle_user_request()`,
      html: `<!-- Generated code based on: "${userPrompt}" -->
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Generated Page</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            padding: 20px;
        }
        .container {
            max-width: 800px;
            margin: 0 auto;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>Your Content Here</h1>
        <p>Implementation based on your request.</p>
    </div>
</body>
</html>`
    };

    return templates[lang] || templates.javascript;
  };

  const handleCopy = () => {
    navigator.clipboard.writeText(generatedCode);
    setCopied(true);
    toast.success('Code copied to clipboard!');
    setTimeout(() => setCopied(false), 2000);
  };

  const handleApply = () => {
    if (onApplyCode) {
      onApplyCode(generatedCode);
      toast.success('Code applied to editor!');
    }
  };

  const handleInsert = () => {
    if (onApplyCode && currentCode) {
      onApplyCode(currentCode + '\n\n' + generatedCode);
      toast.success('Code inserted!');
    }
  };

  return (
    <div className="h-full flex flex-col bg-slate-900">
      {/* Header */}
      <div className="p-4 border-b border-slate-800">
        <div className="flex items-center justify-between mb-3">
          <div className="flex items-center space-x-2">
            <Sparkles className="h-5 w-5 text-purple-400" />
            <h2 className="text-lg font-semibold text-white">AI Agent</h2>
            {hasSavedDraft && (
              <span className="text-xs bg-green-900/30 text-green-400 px-2 py-1 rounded">
                Draft saved
              </span>
            )}
          </div>
          <Select value={selectedProvider} onValueChange={setSelectedProvider}>
            <SelectTrigger className="w-[180px] bg-slate-800 border-slate-700 text-white">
              <SelectValue />
            </SelectTrigger>
            <SelectContent className="bg-slate-800 border-slate-700">
              {mockAIProviders.map(provider => (
                <SelectItem
                  key={provider.id}
                  value={provider.id}
                  className="text-white hover:bg-slate-700"
                >
                  {provider.name}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>
        <p className="text-sm text-slate-400">
          Describe what you want to build and the AI will generate code for you
        </p>
      </div>

      {/* Main Content */}
      <div className="flex-1 overflow-hidden">
        <Tabs value={activeTab} onValueChange={setActiveTab} className="h-full flex flex-col">
          <TabsList className="grid w-full grid-cols-3 bg-slate-950 border-b border-slate-800">
            <TabsTrigger value="input" className="data-[state=active]:bg-slate-800">
              <Send className="h-4 w-4 mr-2" />
              Input
            </TabsTrigger>
            <TabsTrigger value="thinking" className="data-[state=active]:bg-slate-800">
              <Brain className="h-4 w-4 mr-2" />
              Thinking
            </TabsTrigger>
            <TabsTrigger value="output" className="data-[state=active]:bg-slate-800">
              <Code className="h-4 w-4 mr-2" />
              Output
            </TabsTrigger>
          </TabsList>

          {/* Input Tab */}
          <TabsContent value="input" className="flex-1 p-4 overflow-hidden">
            <div className="h-full flex flex-col space-y-3">
              <Textarea
                placeholder="Example: Create a function that validates email addresses\nExample: Build a responsive navbar with dropdown menus\nExample: Add error handling to the existing code"
                value={prompt}
                onChange={(e) => setPrompt(e.target.value)}
                className="flex-1 bg-slate-950 border-slate-700 text-white resize-none"
              />
              <Button
                onClick={handleGenerate}
                disabled={isGenerating || !prompt.trim()}
                className="w-full bg-purple-600 hover:bg-purple-700 text-white"
              >
                {isGenerating ? (
                  <>
                    <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                    Generating...
                  </>
                ) : (
                  <>
                    <Sparkles className="h-4 w-4 mr-2" />
                    Generate Code
                  </>
                )}
              </Button>
            </div>
          </TabsContent>

          {/* Thinking Tab */}
          <TabsContent value="thinking" className="flex-1 overflow-hidden">
            <ScrollArea className="h-full p-4">
              {thinking ? (
                <div className="space-y-2">
                  {thinking.split('\n\n').filter(Boolean).map((step, index) => (
                    <Card key={index} className="bg-slate-950 border-slate-700">
                      <CardContent className="p-3">
                        <p className="text-sm text-slate-300">{step}</p>
                      </CardContent>
                    </Card>
                  ))}
                  {isGenerating && (
                    <div className="flex items-center space-x-2 text-purple-400">
                      <Loader2 className="h-4 w-4 animate-spin" />
                      <span className="text-sm">Thinking...</span>
                    </div>
                  )}
                </div>
              ) : (
                <div className="flex items-center justify-center h-full">
                  <p className="text-slate-500">AI thinking process will appear here...</p>
                </div>
              )}
            </ScrollArea>
          </TabsContent>

          {/* Output Tab */}
          <TabsContent value="output" className="flex-1 overflow-hidden flex flex-col">
            {generatedCode ? (
              <>
                <div className="p-3 border-b border-slate-800 flex items-center justify-between">
                  <span className="text-sm text-slate-400">Generated Code</span>
                  <div className="flex space-x-2">
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={handleCopy}
                      className="border-slate-700 hover:bg-slate-800"
                    >
                      {copied ? (
                        <Check className="h-3 w-3 mr-1" />
                      ) : (
                        <Copy className="h-3 w-3 mr-1" />
                      )}
                      Copy
                    </Button>
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={handleInsert}
                      className="border-slate-700 hover:bg-slate-800"
                    >
                      Insert
                    </Button>
                    <Button
                      size="sm"
                      onClick={handleApply}
                      className="bg-green-600 hover:bg-green-700"
                    >
                      Apply
                    </Button>
                  </div>
                </div>
                <ScrollArea className="flex-1">
                  <pre className="p-4 text-sm text-slate-300 font-mono">
                    <code>{generatedCode}</code>
                  </pre>
                </ScrollArea>
              </>
            ) : (
              <div className="flex items-center justify-center h-full">
                <p className="text-slate-500">Generated code will appear here...</p>
              </div>
            )}
          </TabsContent>
        </Tabs>
      </div>

      {/* Footer Note */}
      <div className="p-3 border-t border-slate-800 bg-slate-950">
        <p className="text-xs text-slate-500 text-center">
          💡 This is a mock demo. Real AI integration requires API keys in Settings.
        </p>
      </div>
    </div>
  );
};

export default AgentPanel;