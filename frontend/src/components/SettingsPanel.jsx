import React, { useState, useEffect } from 'react';
import { Settings, X, Key, Palette, Bell, Shield, Zap, Moon, Sun, Save, Check } from 'lucide-react';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Label } from './ui/label';
import { Switch } from './ui/switch';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './ui/tabs';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './ui/card';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from './ui/dialog';
import { toast } from 'sonner';

const SettingsPanel = () => {
  const [open, setOpen] = useState(false);
  const [settings, setSettings] = useState({
    // AI Settings
    aiProvider: 'emergent',
    openaiKey: '',
    anthropicKey: '',
    geminiKey: '',
    
    // Editor Settings
    theme: 'dark',
    fontSize: 14,
    tabSize: 2,
    wordWrap: true,
    minimap: true,
    lineNumbers: true,
    
    // Notifications
    soundEnabled: true,
    desktopNotifications: false,
    aiResponseNotifications: true,
    
    // Privacy
    telemetry: false,
    codeSharing: true
  });
  
  const [saved, setSaved] = useState(false);

  // Load settings from localStorage
  useEffect(() => {
    const savedSettings = localStorage.getItem('ksr_settings');
    if (savedSettings) {
      try {
        setSettings(prev => ({ ...prev, ...JSON.parse(savedSettings) }));
      } catch (e) {
        console.error('Failed to load settings:', e);
      }
    }
  }, []);

  const handleSave = () => {
    localStorage.setItem('ksr_settings', JSON.stringify(settings));
    setSaved(true);
    toast.success('Settings saved!');
    setTimeout(() => setSaved(false), 2000);
  };

  const updateSetting = (key, value) => {
    setSettings(prev => ({ ...prev, [key]: value }));
  };

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button variant="ghost" size="sm" className="text-slate-300 hover:text-white">
          <Settings className="h-4 w-4" />
        </Button>
      </DialogTrigger>
      <DialogContent className="max-w-2xl bg-slate-900 text-white border-slate-700 max-h-[80vh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2 text-xl">
            <Settings className="h-5 w-5 text-purple-400" />
            Settings
          </DialogTitle>
        </DialogHeader>
        
        <Tabs defaultValue="ai" className="mt-4">
          <TabsList className="grid w-full grid-cols-4 bg-slate-800">
            <TabsTrigger value="ai" className="data-[state=active]:bg-purple-600">
              <Zap className="h-4 w-4 mr-2" />
              AI
            </TabsTrigger>
            <TabsTrigger value="editor" className="data-[state=active]:bg-purple-600">
              <Palette className="h-4 w-4 mr-2" />
              Editor
            </TabsTrigger>
            <TabsTrigger value="notifications" className="data-[state=active]:bg-purple-600">
              <Bell className="h-4 w-4 mr-2" />
              Alerts
            </TabsTrigger>
            <TabsTrigger value="privacy" className="data-[state=active]:bg-purple-600">
              <Shield className="h-4 w-4 mr-2" />
              Privacy
            </TabsTrigger>
          </TabsList>
          
          {/* AI Settings */}
          <TabsContent value="ai" className="space-y-4 mt-4">
            <Card className="bg-slate-800 border-slate-700">
              <CardHeader>
                <CardTitle className="text-lg text-white">AI Provider</CardTitle>
                <CardDescription className="text-slate-400">
                  Configure your AI team's brain power
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-2">
                  <Label className="text-slate-300">Provider</Label>
                  <select
                    value={settings.aiProvider}
                    onChange={(e) => updateSetting('aiProvider', e.target.value)}
                    className="w-full bg-slate-900 border border-slate-600 rounded-md p-2 text-white"
                  >
                    <option value="emergent">🔥 Emergent (Universal Key)</option>
                    <option value="openai">OpenAI (GPT-4)</option>
                    <option value="anthropic">Anthropic (Claude)</option>
                    <option value="gemini">Google (Gemini)</option>
                  </select>
                </div>
                
                {settings.aiProvider === 'emergent' && (
                  <div className="p-3 bg-green-900/20 rounded-lg border border-green-500/30">
                    <p className="text-sm text-green-400">
                      ✅ Using Emergent Universal Key - No additional setup required!
                    </p>
                  </div>
                )}
                
                {settings.aiProvider === 'openai' && (
                  <div className="space-y-2">
                    <Label className="text-slate-300">OpenAI API Key</Label>
                    <Input
                      type="password"
                      placeholder="sk-..."
                      value={settings.openaiKey}
                      onChange={(e) => updateSetting('openaiKey', e.target.value)}
                      className="bg-slate-900 border-slate-600"
                    />
                  </div>
                )}
                
                {settings.aiProvider === 'anthropic' && (
                  <div className="space-y-2">
                    <Label className="text-slate-300">Anthropic API Key</Label>
                    <Input
                      type="password"
                      placeholder="sk-ant-..."
                      value={settings.anthropicKey}
                      onChange={(e) => updateSetting('anthropicKey', e.target.value)}
                      className="bg-slate-900 border-slate-600"
                    />
                  </div>
                )}
                
                {settings.aiProvider === 'gemini' && (
                  <div className="space-y-2">
                    <Label className="text-slate-300">Gemini API Key</Label>
                    <Input
                      type="password"
                      placeholder="AIza..."
                      value={settings.geminiKey}
                      onChange={(e) => updateSetting('geminiKey', e.target.value)}
                      className="bg-slate-900 border-slate-600"
                    />
                  </div>
                )}
              </CardContent>
            </Card>
            
            <Card className="bg-slate-800 border-slate-700">
              <CardHeader>
                <CardTitle className="text-lg text-white">AI Team Status</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-2 gap-3">
                  <div className="flex items-center gap-2 p-2 bg-slate-900 rounded">
                    <span>🤖</span>
                    <span className="text-sm text-slate-300">Dooski_ai</span>
                    <span className="ml-auto text-xs text-green-400">Online</span>
                  </div>
                  <div className="flex items-center gap-2 p-2 bg-slate-900 rounded">
                    <span>🎓</span>
                    <span className="text-sm text-slate-300">Drewski_ai</span>
                    <span className="ml-auto text-xs text-green-400">Online</span>
                  </div>
                  <div className="flex items-center gap-2 p-2 bg-slate-900 rounded">
                    <span>👑</span>
                    <span className="text-sm text-slate-300">King Shadow Reaper</span>
                    <span className="ml-auto text-xs text-green-400">Online</span>
                  </div>
                  <div className="flex items-center gap-2 p-2 bg-slate-900 rounded">
                    <span>💀</span>
                    <span className="text-sm text-slate-300">Emperor Reaperus</span>
                    <span className="ml-auto text-xs text-green-400">Online</span>
                  </div>
                </div>
              </CardContent>
            </Card>
          </TabsContent>
          
          {/* Editor Settings */}
          <TabsContent value="editor" className="space-y-4 mt-4">
            <Card className="bg-slate-800 border-slate-700">
              <CardHeader>
                <CardTitle className="text-lg text-white">Editor Preferences</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label className="text-slate-300">Font Size</Label>
                    <Input
                      type="number"
                      min={10}
                      max={24}
                      value={settings.fontSize}
                      onChange={(e) => updateSetting('fontSize', parseInt(e.target.value))}
                      className="bg-slate-900 border-slate-600"
                    />
                  </div>
                  <div className="space-y-2">
                    <Label className="text-slate-300">Tab Size</Label>
                    <Input
                      type="number"
                      min={2}
                      max={8}
                      value={settings.tabSize}
                      onChange={(e) => updateSetting('tabSize', parseInt(e.target.value))}
                      className="bg-slate-900 border-slate-600"
                    />
                  </div>
                </div>
                
                <div className="space-y-3">
                  <div className="flex items-center justify-between">
                    <Label className="text-slate-300">Word Wrap</Label>
                    <Switch
                      checked={settings.wordWrap}
                      onCheckedChange={(checked) => updateSetting('wordWrap', checked)}
                    />
                  </div>
                  <div className="flex items-center justify-between">
                    <Label className="text-slate-300">Show Minimap</Label>
                    <Switch
                      checked={settings.minimap}
                      onCheckedChange={(checked) => updateSetting('minimap', checked)}
                    />
                  </div>
                  <div className="flex items-center justify-between">
                    <Label className="text-slate-300">Line Numbers</Label>
                    <Switch
                      checked={settings.lineNumbers}
                      onCheckedChange={(checked) => updateSetting('lineNumbers', checked)}
                    />
                  </div>
                </div>
              </CardContent>
            </Card>
          </TabsContent>
          
          {/* Notifications Settings */}
          <TabsContent value="notifications" className="space-y-4 mt-4">
            <Card className="bg-slate-800 border-slate-700">
              <CardHeader>
                <CardTitle className="text-lg text-white">Notification Preferences</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                <div className="flex items-center justify-between">
                  <div>
                    <Label className="text-slate-300">Sound Effects</Label>
                    <p className="text-xs text-slate-500">Play sounds for notifications</p>
                  </div>
                  <Switch
                    checked={settings.soundEnabled}
                    onCheckedChange={(checked) => updateSetting('soundEnabled', checked)}
                  />
                </div>
                <div className="flex items-center justify-between">
                  <div>
                    <Label className="text-slate-300">Desktop Notifications</Label>
                    <p className="text-xs text-slate-500">Show browser notifications</p>
                  </div>
                  <Switch
                    checked={settings.desktopNotifications}
                    onCheckedChange={(checked) => updateSetting('desktopNotifications', checked)}
                  />
                </div>
                <div className="flex items-center justify-between">
                  <div>
                    <Label className="text-slate-300">AI Response Alerts</Label>
                    <p className="text-xs text-slate-500">Notify when AI completes tasks</p>
                  </div>
                  <Switch
                    checked={settings.aiResponseNotifications}
                    onCheckedChange={(checked) => updateSetting('aiResponseNotifications', checked)}
                  />
                </div>
              </CardContent>
            </Card>
          </TabsContent>
          
          {/* Privacy Settings */}
          <TabsContent value="privacy" className="space-y-4 mt-4">
            <Card className="bg-slate-800 border-slate-700">
              <CardHeader>
                <CardTitle className="text-lg text-white">Privacy & Data</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                <div className="flex items-center justify-between">
                  <div>
                    <Label className="text-slate-300">Usage Analytics</Label>
                    <p className="text-xs text-slate-500">Help improve the IDE</p>
                  </div>
                  <Switch
                    checked={settings.telemetry}
                    onCheckedChange={(checked) => updateSetting('telemetry', checked)}
                  />
                </div>
                <div className="flex items-center justify-between">
                  <div>
                    <Label className="text-slate-300">Code Sharing</Label>
                    <p className="text-xs text-slate-500">Allow sharing project links</p>
                  </div>
                  <Switch
                    checked={settings.codeSharing}
                    onCheckedChange={(checked) => updateSetting('codeSharing', checked)}
                  />
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
        
        {/* Save Button */}
        <div className="flex justify-end mt-4 pt-4 border-t border-slate-700">
          <Button onClick={handleSave} className="bg-purple-600 hover:bg-purple-700">
            {saved ? (
              <>
                <Check className="h-4 w-4 mr-2" />
                Saved!
              </>
            ) : (
              <>
                <Save className="h-4 w-4 mr-2" />
                Save Settings
              </>
            )}
          </Button>
        </div>
      </DialogContent>
    </Dialog>
  );
};

export default SettingsPanel;
