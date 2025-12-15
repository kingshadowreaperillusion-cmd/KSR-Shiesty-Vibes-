import React, { useState } from 'react';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from './ui/dialog';
import { Button } from './ui/button';
import { HelpCircle, BookOpen, Zap, Github, Brain, Code } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './ui/tabs';
import { ScrollArea } from './ui/scroll-area';

const HelpDialog = () => {
  const [open, setOpen] = useState(false);

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button
          variant="ghost"
          size="sm"
          className="text-slate-400 hover:text-white"
        >
          <HelpCircle className="h-4 w-4 mr-2" />
          Help
        </Button>
      </DialogTrigger>
      <DialogContent className="max-w-4xl bg-slate-900 border-slate-700 max-h-[90vh]">
        <DialogHeader>
          <DialogTitle className="text-white flex items-center gap-2">
            <BookOpen className="h-5 w-5 text-blue-400" />
            KSR Shiesty Vibes IDE - Help & Guide
          </DialogTitle>
        </DialogHeader>

        <Tabs defaultValue="quickstart" className="w-full">
          <TabsList className="grid w-full grid-cols-4 bg-slate-950">
            <TabsTrigger value="quickstart">Quick Start</TabsTrigger>
            <TabsTrigger value="leviathan">Leviathan AI</TabsTrigger>
            <TabsTrigger value="features">Features</TabsTrigger>
            <TabsTrigger value="shortcuts">Tips</TabsTrigger>
          </TabsList>

          {/* Quick Start Tab */}
          <TabsContent value="quickstart">
            <ScrollArea className="h-[500px] pr-4">
              <div className="space-y-4">
                <Card className="bg-slate-950 border-slate-700">
                  <CardHeader>
                    <CardTitle className="text-lg text-white flex items-center gap-2">
                      <Zap className="h-5 w-5 text-yellow-400" />
                      Get Started in 3 Steps
                    </CardTitle>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <div>
                      <h3 className="text-sm font-semibold text-white mb-2">1. Create a Project</h3>
                      <p className="text-sm text-slate-400">Dashboard → Create Project → Choose language → Start coding</p>
                    </div>
                    <div>
                      <h3 className="text-sm font-semibold text-white mb-2">2. Write Code</h3>
                      <p className="text-sm text-slate-400">Use Monaco Editor (VS Code engine) with auto-complete and syntax highlighting</p>
                    </div>
                    <div>
                      <h3 className="text-sm font-semibold text-white mb-2">3. Run & Get AI Help</h3>
                      <p className="text-sm text-slate-400">Click Run to execute. Use Leviathan AI for code review, debugging, optimization.</p>
                    </div>
                  </CardContent>
                </Card>

                <Card className="bg-slate-950 border-slate-700">
                  <CardHeader>
                    <CardTitle className="text-lg text-white">Supported Languages</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="grid grid-cols-2 gap-3">
                      <div className="flex items-center gap-2 text-sm text-slate-300">
                        <Code className="h-4 w-4 text-yellow-400" />
                        JavaScript (Node.js)
                      </div>
                      <div className="flex items-center gap-2 text-sm text-slate-300">
                        <Code className="h-4 w-4 text-blue-400" />
                        Python 3
                      </div>
                      <div className="flex items-center gap-2 text-sm text-slate-300">
                        <Code className="h-4 w-4 text-orange-400" />
                        HTML/CSS/JS
                      </div>
                      <div className="flex items-center gap-2 text-sm text-slate-300">
                        <Code className="h-4 w-4 text-red-400" />
                        Java
                      </div>
                      <div className="flex items-center gap-2 text-sm text-slate-300">
                        <Code className="h-4 w-4 text-purple-400" />
                        C++
                      </div>
                      <div className="flex items-center gap-2 text-sm text-slate-300">
                        <Code className="h-4 w-4 text-cyan-400" />
                        Go
                      </div>
                      <div className="flex items-center gap-2 text-sm text-slate-300">
                        <Code className="h-4 w-4 text-pink-400" />
                        Rust
                      </div>
                      <div className="flex items-center gap-2 text-sm text-slate-300">
                        <Code className="h-4 w-4 text-green-400" />
                        C
                      </div>
                    </div>
                  </CardContent>
                </Card>

                <Card className="bg-blue-950/20 border-blue-900/30">
                  <CardContent className="p-4">
                    <p className="text-sm text-slate-300">
                      <strong className="text-blue-400">Auto-Save:</strong> Your code saves every 2 seconds automatically. Never worry about losing work!
                    </p>
                  </CardContent>
                </Card>
              </div>
            </ScrollArea>
          </TabsContent>

          {/* Leviathan AI Tab */}
          <TabsContent value="leviathan">
            <ScrollArea className="h-[500px] pr-4">
              <div className="space-y-4">
                <Card className="bg-gradient-to-br from-purple-950/50 to-blue-950/50 border-purple-700/30">
                  <CardHeader>
                    <CardTitle className="text-lg text-white flex items-center gap-2">
                      <Brain className="h-5 w-5 text-purple-400" />
                      Leviathan AI Court System
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <p className="text-sm text-slate-300 mb-4">
                      Your external AI orchestration system with 5 specialized agents for different coding tasks.
                    </p>
                  </CardContent>
                </Card>

                {/* Agents */}
                <div className="grid gap-3">
                  <Card className="bg-slate-950 border-purple-700/30">
                    <CardContent className="p-4">
                      <div className="flex items-start gap-3">
                        <span className="text-3xl">🧠</span>
                        <div className="flex-1">
                          <h3 className="text-sm font-semibold text-white">Mindflayer & Flay</h3>
                          <p className="text-xs text-slate-400 mt-1">Task: <code className="bg-slate-900 px-1 py-0.5 rounded">review</code></p>
                          <p className="text-xs text-slate-400 mt-2">Code quality, best practices, security checks. Use when you need professional code review.</p>
                        </div>
                      </div>
                    </CardContent>
                  </Card>

                  <Card className="bg-slate-950 border-blue-700/30">
                    <CardContent className="p-4">
                      <div className="flex items-start gap-3">
                        <span className="text-3xl">🔍</span>
                        <div className="flex-1">
                          <h3 className="text-sm font-semibold text-white">Lady Ada</h3>
                          <p className="text-xs text-slate-400 mt-1">Task: <code className="bg-slate-900 px-1 py-0.5 rounded">debug</code></p>
                          <p className="text-xs text-slate-400 mt-2">Find bugs and logic errors. Use when code isn't working as expected.</p>
                        </div>
                      </div>
                    </CardContent>
                  </Card>

                  <Card className="bg-slate-950 border-green-700/30">
                    <CardContent className="p-4">
                      <div className="flex items-start gap-3">
                        <span className="text-3xl">⚡</span>
                        <div className="flex-1">
                          <h3 className="text-sm font-semibold text-white">Code Genie</h3>
                          <p className="text-xs text-slate-400 mt-1">Task: <code className="bg-slate-900 px-1 py-0.5 rounded">optimize</code></p>
                          <p className="text-xs text-slate-400 mt-2">Performance optimization, refactoring. Use when code works but needs improvement.</p>
                        </div>
                      </div>
                    </CardContent>
                  </Card>

                  <Card className="bg-slate-950 border-yellow-700/30">
                    <CardContent className="p-4">
                      <div className="flex items-start gap-3">
                        <span className="text-3xl">📚</span>
                        <div className="flex-1">
                          <h3 className="text-sm font-semibold text-white">Merlin</h3>
                          <p className="text-xs text-slate-400 mt-1">Task: <code className="bg-slate-900 px-1 py-0.5 rounded">explain</code></p>
                          <p className="text-xs text-slate-400 mt-2">Code explanation and learning. Use when you want to understand how something works.</p>
                        </div>
                      </div>
                    </CardContent>
                  </Card>

                  <Card className="bg-slate-950 border-red-700/30">
                    <CardContent className="p-4">
                      <div className="flex items-start gap-3">
                        <span className="text-3xl">💨</span>
                        <div className="flex-1">
                          <h3 className="text-sm font-semibold text-white">Quicksilver</h3>
                          <p className="text-xs text-slate-400 mt-1">Task: <code className="bg-slate-900 px-1 py-0.5 rounded">research</code></p>
                          <p className="text-xs text-slate-400 mt-2">Fast analysis and quick insights. Use for rapid feedback.</p>
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                </div>

                <Card className="bg-yellow-950/20 border-yellow-900/30">
                  <CardContent className="p-4">
                    <p className="text-xs text-slate-300">
                      <strong className="text-yellow-400">Setup:</strong> Click "Leviathan AI" → Configure → Enter your system URL and API token → Start using!
                    </p>
                  </CardContent>
                </Card>
              </div>
            </ScrollArea>
          </TabsContent>

          {/* Features Tab */}
          <TabsContent value="features">
            <ScrollArea className="h-[500px] pr-4">
              <div className="space-y-3">
                <Card className="bg-slate-950 border-slate-700">
                  <CardContent className="p-4">
                    <h3 className="text-sm font-semibold text-white mb-2">🎨 Monaco Editor</h3>
                    <p className="text-xs text-slate-400">Same powerful editor as VS Code with syntax highlighting, auto-complete, and error detection.</p>
                  </CardContent>
                </Card>

                <Card className="bg-slate-950 border-slate-700">
                  <CardContent className="p-4">
                    <h3 className="text-sm font-semibold text-white mb-2">💾 Auto-Save & Drafts</h3>
                    <p className="text-xs text-slate-400">Code saves every 2 seconds. Prompts auto-save to Drafts. Never lose work even after crashes.</p>
                  </CardContent>
                </Card>

                <Card className="bg-slate-950 border-slate-700">
                  <CardContent className="p-4">
                    <h3 className="text-sm font-semibold text-white mb-2">⚡ Real Code Execution</h3>
                    <p className="text-xs text-slate-400">Run code on server (not browser). Supports 8 languages with proper compilation and execution.</p>
                  </CardContent>
                </Card>

                <Card className="bg-slate-950 border-slate-700">
                  <CardContent className="p-4">
                    <h3 className="text-sm font-semibold text-white mb-2">👁️ Live Preview</h3>
                    <p className="text-xs text-slate-400">For HTML/CSS/JS projects, see your website render in real-time with the Preview panel.</p>
                  </CardContent>
                </Card>

                <Card className="bg-slate-950 border-slate-700">
                  <CardContent className="p-4">
                    <h3 className="text-sm font-semibold text-white mb-2 flex items-center gap-2">
                      <Github className="h-4 w-4" />
                      GitHub Backup
                    </h3>
                    <p className="text-xs text-slate-400">One-click backup to GitHub. Configure once, push anytime. Never lose your projects.</p>
                  </CardContent>
                </Card>

                <Card className="bg-slate-950 border-slate-700">
                  <CardContent className="p-4">
                    <h3 className="text-sm font-semibold text-white mb-2">🔗 Project Sharing</h3>
                    <p className="text-xs text-slate-400">Share projects with unique links. Team members can view your code instantly.</p>
                  </CardContent>
                </Card>

                <Card className="bg-slate-950 border-slate-700">
                  <CardContent className="p-4">
                    <h3 className="text-sm font-semibold text-white mb-2">🗂️ File Management</h3>
                    <p className="text-xs text-slate-400">Multi-file projects with folder structure. Edit, rename, delete files easily.</p>
                  </CardContent>
                </Card>
              </div>
            </ScrollArea>
          </TabsContent>

          {/* Tips Tab */}
          <TabsContent value="shortcuts">
            <ScrollArea className="h-[500px] pr-4">
              <div className="space-y-4">
                <Card className="bg-slate-950 border-slate-700">
                  <CardHeader>
                    <CardTitle className="text-lg text-white">Keyboard Shortcuts</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-2 text-sm">
                      <div className="flex justify-between">
                        <span className="text-slate-400">Save code</span>
                        <code className="bg-slate-900 px-2 py-1 rounded text-slate-300">Ctrl/Cmd + S</code>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-slate-400">Find</span>
                        <code className="bg-slate-900 px-2 py-1 rounded text-slate-300">Ctrl/Cmd + F</code>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-slate-400">Replace</span>
                        <code className="bg-slate-900 px-2 py-1 rounded text-slate-300">Ctrl/Cmd + H</code>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-slate-400">Comment line</span>
                        <code className="bg-slate-900 px-2 py-1 rounded text-slate-300">Ctrl/Cmd + /</code>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-slate-400">Move line up/down</span>
                        <code className="bg-slate-900 px-2 py-1 rounded text-slate-300">Alt + ↑/↓</code>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-slate-400">Duplicate line</span>
                        <code className="bg-slate-900 px-2 py-1 rounded text-slate-300">Alt + Shift + ↑/↓</code>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                <Card className="bg-slate-950 border-slate-700">
                  <CardHeader>
                    <CardTitle className="text-lg text-white">Pro Tips</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-3">
                      <div>
                        <p className="text-sm font-semibold text-white">1. Use Leviathan for Serious Work</p>
                        <p className="text-xs text-slate-400 mt-1">It's your most powerful tool with 5 specialized agents.</p>
                      </div>
                      <div>
                        <p className="text-sm font-semibold text-white">2. Add Context to AI Requests</p>
                        <p className="text-xs text-slate-400 mt-1">Tell AI: "This is production code" vs "Just learning" for better results.</p>
                      </div>
                      <div>
                        <p className="text-sm font-semibold text-white">3. Check Drafts Regularly</p>
                        <p className="text-xs text-slate-400 mt-1">All your prompts are saved. Click Drafts to recover old ones.</p>
                      </div>
                      <div>
                        <p className="text-sm font-semibold text-white">4. GitHub Backup Weekly</p>
                        <p className="text-xs text-slate-400 mt-1">Push important projects to GitHub for safe keeping.</p>
                      </div>
                      <div>
                        <p className="text-sm font-semibold text-white">5. Right Agent for Right Job</p>
                        <p className="text-xs text-slate-400 mt-1">Use Lady Ada for bugs, not Mindflayer. Each agent specializes.</p>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                <Card className="bg-green-950/20 border-green-900/30">
                  <CardContent className="p-4">
                    <p className="text-xs text-slate-300">
                      <strong className="text-green-400">Need More Help?</strong> Check the complete user guide at <code className="bg-slate-900 px-1 py-0.5 rounded">/app/USER_GUIDE.md</code>
                    </p>
                  </CardContent>
                </Card>
              </div>
            </ScrollArea>
          </TabsContent>
        </Tabs>
      </DialogContent>
    </Dialog>
  );
};

export default HelpDialog;