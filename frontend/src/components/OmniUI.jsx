import React, { useState, useEffect } from 'react';
import { 
  Palette, Wand2, Sun, Moon, Layout, Sliders, 
  Save, RotateCcw, Sparkles, Check, Eye, 
  Monitor, Smartphone, Columns, PanelLeft, PanelRight,
  Maximize2, Minimize2, Loader2
} from 'lucide-react';
import { Button } from './ui/button';
import { Slider } from './ui/slider';
import { Switch } from './ui/switch';
import { Label } from './ui/label';
import { Input } from './ui/input';
import { Textarea } from './ui/textarea';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './ui/tabs';
import { Badge } from './ui/badge';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from './ui/dialog';
import { ScrollArea } from './ui/scroll-area';
import { toast } from 'sonner';
import { api } from '../services/api';

// Preset themes
const PRESET_THEMES = {
  midnight: {
    name: 'Midnight',
    colors: {
      bg: '#0a0a0f',
      surface: '#12121a',
      primary: '#8b5cf6',
      secondary: '#ec4899',
      accent: '#06b6d4',
      text: '#e2e8f0',
      muted: '#64748b'
    }
  },
  ocean: {
    name: 'Ocean Deep',
    colors: {
      bg: '#0c1222',
      surface: '#1a2744',
      primary: '#0ea5e9',
      secondary: '#14b8a6',
      accent: '#f59e0b',
      text: '#f1f5f9',
      muted: '#94a3b8'
    }
  },
  forest: {
    name: 'Forest',
    colors: {
      bg: '#0f1a0f',
      surface: '#1a2a1a',
      primary: '#22c55e',
      secondary: '#84cc16',
      accent: '#f97316',
      text: '#ecfdf5',
      muted: '#86efac'
    }
  },
  sunset: {
    name: 'Sunset',
    colors: {
      bg: '#1a0a0a',
      surface: '#2a1515',
      primary: '#f97316',
      secondary: '#ef4444',
      accent: '#fbbf24',
      text: '#fef2f2',
      muted: '#fca5a5'
    }
  },
  cyberpunk: {
    name: 'Cyberpunk',
    colors: {
      bg: '#0d0d0d',
      surface: '#1a1a2e',
      primary: '#ff00ff',
      secondary: '#00ffff',
      accent: '#ffff00',
      text: '#ffffff',
      muted: '#888888'
    }
  },
  minimal: {
    name: 'Minimal Light',
    colors: {
      bg: '#fafafa',
      surface: '#ffffff',
      primary: '#18181b',
      secondary: '#3f3f46',
      accent: '#2563eb',
      text: '#18181b',
      muted: '#71717a'
    }
  }
};

// Layout presets
const LAYOUT_PRESETS = {
  default: { name: 'Default', fileWidth: 240, aiWidth: 380, previewSplit: 50 },
  codeFirst: { name: 'Code First', fileWidth: 200, aiWidth: 320, previewSplit: 70 },
  balanced: { name: 'Balanced', fileWidth: 260, aiWidth: 400, previewSplit: 50 },
  minimal: { name: 'Minimal', fileWidth: 180, aiWidth: 300, previewSplit: 60 },
  wide: { name: 'Wide View', fileWidth: 280, aiWidth: 420, previewSplit: 45 }
};

const OmniUI = ({ isOpen, onClose, onApplyTheme, currentTheme }) => {
  const [activeTab, setActiveTab] = useState('themes');
  const [selectedTheme, setSelectedTheme] = useState('midnight');
  const [customColors, setCustomColors] = useState(PRESET_THEMES.midnight.colors);
  const [layout, setLayout] = useState(LAYOUT_PRESETS.default);
  const [aiPrompt, setAiPrompt] = useState('');
  const [isGenerating, setIsGenerating] = useState(false);
  const [previewMode, setPreviewMode] = useState(false);
  
  // UI preferences
  const [preferences, setPreferences] = useState({
    animations: true,
    smoothScrolling: true,
    compactMode: false,
    showLineNumbers: true,
    minimap: true,
    fontSize: 14,
    fontFamily: 'JetBrains Mono',
    cursorStyle: 'line',
    tabSize: 2
  });

  // Apply theme to document
  const applyThemeToDocument = (colors) => {
    const root = document.documentElement;
    Object.entries(colors).forEach(([key, value]) => {
      root.style.setProperty(`--omni-${key}`, value);
    });
  };

  // Preview theme temporarily
  useEffect(() => {
    if (previewMode) {
      applyThemeToDocument(customColors);
    }
  }, [customColors, previewMode]);

  // Generate theme with AI
  const generateAITheme = async () => {
    if (!aiPrompt.trim()) {
      toast.error('Please describe your ideal theme');
      return;
    }

    setIsGenerating(true);
    
    try {
      const response = await api.post('/api/ai/chat', {
        ai_type: 'dooski',
        message: `Generate a color theme for a code editor based on this description: "${aiPrompt}"
        
Return ONLY a JSON object with these exact keys and hex color values:
{
  "bg": "#hexcolor",
  "surface": "#hexcolor", 
  "primary": "#hexcolor",
  "secondary": "#hexcolor",
  "accent": "#hexcolor",
  "text": "#hexcolor",
  "muted": "#hexcolor"
}

Make the colors cohesive, accessible (good contrast), and matching the mood described.
Output ONLY the JSON, no explanations.`
      });

      const text = response.data.response || response.data.message || '';
      console.log('AI response:', text);
      
      const jsonMatch = text.match(/\{[\s\S]*\}/);
      
      if (jsonMatch) {
        try {
          const colors = JSON.parse(jsonMatch[0]);
          // Validate that all required keys are present and are valid hex colors
          const requiredKeys = ['bg', 'surface', 'primary', 'secondary', 'accent', 'text', 'muted'];
          const hexRegex = /^#[0-9A-Fa-f]{6}$/;
          
          const validColors = {};
          for (const key of requiredKeys) {
            if (colors[key] && hexRegex.test(colors[key])) {
              validColors[key] = colors[key];
            } else {
              // Use fallback from current theme
              validColors[key] = customColors[key] || PRESET_THEMES.midnight.colors[key];
            }
          }
          
          setCustomColors(validColors);
          setPreviewMode(true);
          toast.success('AI theme generated! Preview is active.');
        } catch (parseError) {
          console.error('JSON parse error:', parseError);
          toast.error('Failed to parse theme colors');
        }
      } else {
        console.error('No JSON found in response:', text);
        toast.error('AI did not return valid theme colors');
      }
    } catch (error) {
      console.error('AI theme generation failed:', error);
      toast.error(`Failed to generate theme: ${error.message || 'Unknown error'}`);
    } finally {
      setIsGenerating(false);
    }
  };

  // Save theme
  const saveTheme = () => {
    const themeData = {
      colors: customColors,
      layout,
      preferences
    };
    
    localStorage.setItem('omniui-theme', JSON.stringify(themeData));
    
    if (onApplyTheme) {
      onApplyTheme(themeData);
    }
    
    toast.success('Theme saved!');
  };

  // Reset to default
  const resetTheme = () => {
    setCustomColors(PRESET_THEMES.midnight.colors);
    setLayout(LAYOUT_PRESETS.default);
    setPreviewMode(false);
    
    // Clear CSS variables
    const root = document.documentElement;
    Object.keys(customColors).forEach(key => {
      root.style.removeProperty(`--omni-${key}`);
    });
    
    toast.success('Reset to default');
  };

  return (
    <Dialog open={isOpen} onOpenChange={onClose}>
      <DialogContent className="max-w-4xl max-h-[90vh] bg-slate-950 border-slate-800 p-0 overflow-hidden">
        <DialogHeader className="px-6 py-4 border-b border-slate-800">
          <DialogTitle className="flex items-center gap-3 text-white">
            <div className="p-2 rounded-lg bg-gradient-to-br from-purple-600 to-pink-600">
              <Wand2 className="h-5 w-5" />
            </div>
            <div>
              <span className="text-xl font-bold">OmniUI</span>
              <p className="text-sm text-slate-400 font-normal">AI-Powered UI Customization</p>
            </div>
          </DialogTitle>
        </DialogHeader>

        <div className="flex h-[calc(90vh-120px)]">
          {/* Sidebar Tabs */}
          <div className="w-48 border-r border-slate-800 bg-slate-900/50">
            <div className="p-2 space-y-1">
              {[
                { id: 'themes', icon: Palette, label: 'Themes' },
                { id: 'ai', icon: Sparkles, label: 'AI Designer' },
                { id: 'layout', icon: Layout, label: 'Layout' },
                { id: 'editor', icon: Sliders, label: 'Editor' }
              ].map(tab => (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`w-full flex items-center gap-3 px-3 py-2 rounded-lg transition-all ${
                    activeTab === tab.id
                      ? 'bg-purple-600 text-white'
                      : 'text-slate-400 hover:text-white hover:bg-slate-800'
                  }`}
                >
                  <tab.icon className="h-4 w-4" />
                  <span className="text-sm">{tab.label}</span>
                </button>
              ))}
            </div>
            
            {/* Preview Toggle */}
            <div className="p-4 border-t border-slate-800 mt-4">
              <div className="flex items-center justify-between">
                <Label className="text-slate-400 text-xs">Live Preview</Label>
                <Switch
                  checked={previewMode}
                  onCheckedChange={setPreviewMode}
                />
              </div>
            </div>
          </div>

          {/* Main Content */}
          <ScrollArea className="flex-1">
            <div className="p-6">
              {/* Themes Tab */}
              {activeTab === 'themes' && (
                <div className="space-y-6">
                  <div>
                    <h3 className="text-lg font-semibold text-white mb-4">Preset Themes</h3>
                    <div className="grid grid-cols-3 gap-3">
                      {Object.entries(PRESET_THEMES).map(([key, theme]) => (
                        <button
                          key={key}
                          onClick={() => {
                            setSelectedTheme(key);
                            setCustomColors(theme.colors);
                          }}
                          className={`p-4 rounded-lg border-2 transition-all ${
                            selectedTheme === key
                              ? 'border-purple-500 bg-slate-800'
                              : 'border-slate-700 hover:border-slate-600 bg-slate-900'
                          }`}
                        >
                          <div className="flex gap-1 mb-2">
                            {Object.values(theme.colors).slice(0, 5).map((color, i) => (
                              <div
                                key={i}
                                className="w-4 h-4 rounded-full"
                                style={{ backgroundColor: color }}
                              />
                            ))}
                          </div>
                          <p className="text-sm text-white font-medium">{theme.name}</p>
                        </button>
                      ))}
                    </div>
                  </div>

                  <div>
                    <h3 className="text-lg font-semibold text-white mb-4">Custom Colors</h3>
                    <div className="grid grid-cols-2 gap-4">
                      {Object.entries(customColors).map(([key, value]) => (
                        <div key={key} className="flex items-center gap-3">
                          <input
                            type="color"
                            value={value}
                            onChange={(e) => setCustomColors(prev => ({
                              ...prev,
                              [key]: e.target.value
                            }))}
                            className="w-10 h-10 rounded cursor-pointer border-0"
                          />
                          <div className="flex-1">
                            <Label className="text-slate-400 text-xs capitalize">{key}</Label>
                            <Input
                              value={value}
                              onChange={(e) => setCustomColors(prev => ({
                                ...prev,
                                [key]: e.target.value
                              }))}
                              className="h-8 bg-slate-800 border-slate-700 text-white text-xs"
                            />
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              )}

              {/* AI Designer Tab */}
              {activeTab === 'ai' && (
                <div className="space-y-6">
                  <div className="text-center py-4">
                    <div className="w-16 h-16 mx-auto mb-4 rounded-full bg-gradient-to-br from-purple-600 to-pink-600 flex items-center justify-center">
                      <Sparkles className="h-8 w-8 text-white" />
                    </div>
                    <h3 className="text-xl font-bold text-white mb-2">AI Theme Designer</h3>
                    <p className="text-slate-400 text-sm max-w-md mx-auto">
                      Describe your ideal theme and let AI generate the perfect color palette for you.
                    </p>
                  </div>

                  <div className="space-y-4">
                    <Textarea
                      value={aiPrompt}
                      onChange={(e) => setAiPrompt(e.target.value)}
                      placeholder="Example: A calm ocean theme with deep blues and subtle teal accents, easy on the eyes for late night coding..."
                      className="min-h-[120px] bg-slate-900 border-slate-700 text-white"
                    />
                    
                    <div className="flex gap-2">
                      {['Calm & Professional', 'Dark & Mysterious', 'Vibrant & Energetic', 'Nature Inspired'].map(suggestion => (
                        <Button
                          key={suggestion}
                          size="sm"
                          variant="outline"
                          onClick={() => setAiPrompt(suggestion)}
                          className="text-xs"
                        >
                          {suggestion}
                        </Button>
                      ))}
                    </div>

                    <Button
                      onClick={generateAITheme}
                      disabled={isGenerating || !aiPrompt.trim()}
                      className="w-full bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700"
                    >
                      {isGenerating ? (
                        <>
                          <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                          Generating...
                        </>
                      ) : (
                        <>
                          <Wand2 className="h-4 w-4 mr-2" />
                          Generate Theme
                        </>
                      )}
                    </Button>
                  </div>

                  {/* Preview */}
                  {previewMode && (
                    <div className="p-4 rounded-lg border border-slate-700" style={{ backgroundColor: customColors.bg }}>
                      <p className="text-sm font-medium mb-2" style={{ color: customColors.text }}>Theme Preview</p>
                      <div className="flex gap-2 mb-2">
                        <Badge style={{ backgroundColor: customColors.primary, color: customColors.bg }}>Primary</Badge>
                        <Badge style={{ backgroundColor: customColors.secondary, color: customColors.bg }}>Secondary</Badge>
                        <Badge style={{ backgroundColor: customColors.accent, color: customColors.bg }}>Accent</Badge>
                      </div>
                      <p className="text-xs" style={{ color: customColors.muted }}>
                        Muted text for less important information
                      </p>
                    </div>
                  )}
                </div>
              )}

              {/* Layout Tab */}
              {activeTab === 'layout' && (
                <div className="space-y-6">
                  <div>
                    <h3 className="text-lg font-semibold text-white mb-4">Layout Presets</h3>
                    <div className="grid grid-cols-2 gap-3">
                      {Object.entries(LAYOUT_PRESETS).map(([key, preset]) => (
                        <button
                          key={key}
                          onClick={() => setLayout(preset)}
                          className={`p-4 rounded-lg border-2 text-left transition-all ${
                            layout.name === preset.name
                              ? 'border-purple-500 bg-slate-800'
                              : 'border-slate-700 hover:border-slate-600 bg-slate-900'
                          }`}
                        >
                          <div className="flex items-center gap-2 mb-2">
                            <Layout className="h-4 w-4 text-purple-400" />
                            <span className="text-white font-medium">{preset.name}</span>
                          </div>
                          <div className="flex h-8 gap-1 rounded overflow-hidden bg-slate-700">
                            <div className="bg-slate-600" style={{ width: `${(preset.fileWidth / 900) * 100}%` }} />
                            <div className="flex-1 bg-slate-500" />
                            <div className="bg-slate-600" style={{ width: `${(preset.aiWidth / 900) * 100}%` }} />
                          </div>
                        </button>
                      ))}
                    </div>
                  </div>

                  <div className="space-y-4">
                    <h3 className="text-lg font-semibold text-white">Fine Tune</h3>
                    
                    <div>
                      <Label className="text-slate-400 text-sm">File Panel Width: {layout.fileWidth}px</Label>
                      <Slider
                        value={[layout.fileWidth]}
                        onValueChange={([v]) => setLayout(prev => ({ ...prev, fileWidth: v }))}
                        min={160}
                        max={400}
                        step={10}
                        className="mt-2"
                      />
                    </div>

                    <div>
                      <Label className="text-slate-400 text-sm">AI Panel Width: {layout.aiWidth}px</Label>
                      <Slider
                        value={[layout.aiWidth]}
                        onValueChange={([v]) => setLayout(prev => ({ ...prev, aiWidth: v }))}
                        min={280}
                        max={500}
                        step={10}
                        className="mt-2"
                      />
                    </div>

                    <div>
                      <Label className="text-slate-400 text-sm">Preview Split: {layout.previewSplit}%</Label>
                      <Slider
                        value={[layout.previewSplit]}
                        onValueChange={([v]) => setLayout(prev => ({ ...prev, previewSplit: v }))}
                        min={30}
                        max={70}
                        step={5}
                        className="mt-2"
                      />
                    </div>
                  </div>
                </div>
              )}

              {/* Editor Tab */}
              {activeTab === 'editor' && (
                <div className="space-y-6">
                  <div className="grid grid-cols-2 gap-6">
                    <div className="space-y-4">
                      <h3 className="text-lg font-semibold text-white">Appearance</h3>
                      
                      <div className="flex items-center justify-between">
                        <Label className="text-slate-300">Show Line Numbers</Label>
                        <Switch
                          checked={preferences.showLineNumbers}
                          onCheckedChange={(v) => setPreferences(prev => ({ ...prev, showLineNumbers: v }))}
                        />
                      </div>

                      <div className="flex items-center justify-between">
                        <Label className="text-slate-300">Show Minimap</Label>
                        <Switch
                          checked={preferences.minimap}
                          onCheckedChange={(v) => setPreferences(prev => ({ ...prev, minimap: v }))}
                        />
                      </div>

                      <div className="flex items-center justify-between">
                        <Label className="text-slate-300">Compact Mode</Label>
                        <Switch
                          checked={preferences.compactMode}
                          onCheckedChange={(v) => setPreferences(prev => ({ ...prev, compactMode: v }))}
                        />
                      </div>

                      <div>
                        <Label className="text-slate-400 text-sm">Font Size: {preferences.fontSize}px</Label>
                        <Slider
                          value={[preferences.fontSize]}
                          onValueChange={([v]) => setPreferences(prev => ({ ...prev, fontSize: v }))}
                          min={10}
                          max={24}
                          step={1}
                          className="mt-2"
                        />
                      </div>
                    </div>

                    <div className="space-y-4">
                      <h3 className="text-lg font-semibold text-white">Behavior</h3>
                      
                      <div className="flex items-center justify-between">
                        <Label className="text-slate-300">Animations</Label>
                        <Switch
                          checked={preferences.animations}
                          onCheckedChange={(v) => setPreferences(prev => ({ ...prev, animations: v }))}
                        />
                      </div>

                      <div className="flex items-center justify-between">
                        <Label className="text-slate-300">Smooth Scrolling</Label>
                        <Switch
                          checked={preferences.smoothScrolling}
                          onCheckedChange={(v) => setPreferences(prev => ({ ...prev, smoothScrolling: v }))}
                        />
                      </div>

                      <div>
                        <Label className="text-slate-400 text-sm">Tab Size: {preferences.tabSize}</Label>
                        <Slider
                          value={[preferences.tabSize]}
                          onValueChange={([v]) => setPreferences(prev => ({ ...prev, tabSize: v }))}
                          min={2}
                          max={8}
                          step={2}
                          className="mt-2"
                        />
                      </div>
                    </div>
                  </div>
                </div>
              )}
            </div>
          </ScrollArea>
        </div>

        {/* Footer Actions */}
        <div className="px-6 py-4 border-t border-slate-800 flex items-center justify-between bg-slate-900/50">
          <Button
            variant="ghost"
            onClick={resetTheme}
            className="text-slate-400 hover:text-white"
          >
            <RotateCcw className="h-4 w-4 mr-2" />
            Reset
          </Button>
          
          <div className="flex gap-2">
            <Button
              variant="outline"
              onClick={() => {
                setPreviewMode(!previewMode);
                if (!previewMode) {
                  applyThemeToDocument(customColors);
                }
              }}
            >
              <Eye className="h-4 w-4 mr-2" />
              {previewMode ? 'Disable Preview' : 'Preview'}
            </Button>
            <Button
              onClick={saveTheme}
              className="bg-purple-600 hover:bg-purple-700"
            >
              <Save className="h-4 w-4 mr-2" />
              Save Theme
            </Button>
          </div>
        </div>
      </DialogContent>
    </Dialog>
  );
};

export default OmniUI;
