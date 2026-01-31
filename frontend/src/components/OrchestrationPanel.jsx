import React, { useState, useEffect } from 'react';
import { 
  Zap, Play, CheckCircle2, Circle, Clock, ArrowRight, 
  Shield, Crown, Bot, Palette, GraduationCap, Skull,
  AlertTriangle, AlertCircle, Info, ChevronDown, ChevronUp
} from 'lucide-react';
import { Button } from './ui/button';
import { ScrollArea } from './ui/scroll-area';
import { Progress } from './ui/progress';
import { toast } from 'sonner';

const API_URL = process.env.REACT_APP_BACKEND_URL;

const AGENT_INFO = {
  dooski: { icon: '🤖', name: 'Dooski_ai', color: 'text-blue-400' },
  drewski: { icon: '🎓', name: 'Drewski_ai', color: 'text-green-400' },
  king: { icon: '👑', name: 'King Shadow Reaper', color: 'text-purple-400' },
  emperor: { icon: '💀', name: 'Emperor Reaperus Prime', color: 'text-red-400' },
  drewfilmedit: { icon: '🎬', name: 'Drewfilmedit', color: 'text-pink-400' },
  drewshibesty: { icon: '🛡️', name: 'Drew Shiesty', color: 'text-amber-400' }
};

const PATTERN_ICONS = {
  full_feature: <Zap className="h-4 w-4" />,
  code_review: <Shield className="h-4 w-4" />,
  bug_hunt: <AlertTriangle className="h-4 w-4" />,
  refactor: <Bot className="h-4 w-4" />,
  ui_overhaul: <Palette className="h-4 w-4" />
};

const OrchestrationPanel = ({ code, language, onCodeUpdate }) => {
  const [patterns, setPatterns] = useState({});
  const [activeChain, setActiveChain] = useState(null);
  const [chainSteps, setChainSteps] = useState([]);
  const [currentStep, setCurrentStep] = useState(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const [expanded, setExpanded] = useState(true);

  const getAuthHeaders = () => {
    const token = localStorage.getItem('token');
    return token ? { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' } : {};
  };

  useEffect(() => {
    loadPatterns();
  }, []);

  const loadPatterns = async () => {
    try {
      const response = await fetch(`${API_URL}/api/ai/orchestrate/patterns`, {
        headers: getAuthHeaders()
      });
      const data = await response.json();
      if (data.success) {
        setPatterns(data.patterns);
      }
    } catch (error) {
      console.error('Failed to load patterns:', error);
    }
  };

  const startOrchestration = async (patternName) => {
    setIsProcessing(true);
    try {
      const response = await fetch(`${API_URL}/api/ai/orchestrate/start`, {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify({
          pattern: patternName,
          message: `Execute ${patternName} pattern on current code`
        })
      });
      
      const data = await response.json();
      if (data.success) {
        setActiveChain(data.chain);
        setChainSteps(data.chain.steps.map((s, i) => ({
          ...s,
          status: i === 0 ? 'active' : 'pending',
          result: null
        })));
        setCurrentStep(data.next_step);
        toast.success(`🚀 Started ${patternName} orchestration!`);
      }
    } catch (error) {
      console.error('Orchestration error:', error);
      toast.error('Failed to start orchestration');
    } finally {
      setIsProcessing(false);
    }
  };

  const executeCurrentStep = async () => {
    if (!currentStep || !activeChain) return;
    
    setIsProcessing(true);
    try {
      // Simulate AI processing for the step
      await new Promise(r => setTimeout(r, 2000));
      
      // Complete the step
      const response = await fetch(`${API_URL}/api/ai/orchestrate/${activeChain.id}/complete`, {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify({
          result: {
            agent: currentStep.agent,
            task: currentStep.task,
            output: `Completed by ${AGENT_INFO[currentStep.agent]?.name || currentStep.agent}`,
            timestamp: new Date().toISOString()
          }
        })
      });
      
      const data = await response.json();
      
      // Update steps
      setChainSteps(prev => prev.map((step, i) => {
        if (i === currentStep.step_number - 1) {
          return { ...step, status: 'completed', result: data };
        }
        if (i === currentStep.step_number) {
          return { ...step, status: 'active' };
        }
        return step;
      }));
      
      if (data.chain_status === 'completed') {
        setCurrentStep(null);
        toast.success('🎉 Orchestration complete!');
      } else if (data.next_step) {
        setCurrentStep(data.next_step);
      }
    } catch (error) {
      console.error('Step execution error:', error);
      toast.error('Failed to execute step');
    } finally {
      setIsProcessing(false);
    }
  };

  const resetChain = () => {
    setActiveChain(null);
    setChainSteps([]);
    setCurrentStep(null);
  };

  return (
    <div className="bg-slate-900 border border-slate-800 rounded-lg overflow-hidden">
      {/* Header */}
      <button
        onClick={() => setExpanded(!expanded)}
        className="w-full p-3 flex items-center justify-between bg-slate-800/50 hover:bg-slate-800 transition-colors"
      >
        <div className="flex items-center gap-2">
          <Skull className="h-4 w-4 text-red-400" />
          <span className="text-sm font-medium text-white">Emperor's Orchestration</span>
          {activeChain && (
            <span className="text-xs bg-purple-600/30 text-purple-300 px-2 py-0.5 rounded">
              {activeChain.pattern}
            </span>
          )}
        </div>
        {expanded ? <ChevronUp className="h-4 w-4 text-slate-400" /> : <ChevronDown className="h-4 w-4 text-slate-400" />}
      </button>

      {expanded && (
        <div className="p-3 space-y-4">
          {!activeChain ? (
            /* Pattern Selection */
            <div className="space-y-2">
              <p className="text-xs text-slate-400">Select an orchestration pattern:</p>
              <div className="grid grid-cols-2 gap-2">
                {Object.entries(patterns).map(([name, pattern]) => (
                  <button
                    key={name}
                    onClick={() => startOrchestration(name)}
                    disabled={isProcessing}
                    className="p-2 bg-slate-800 rounded-lg hover:bg-slate-700 transition-colors text-left group"
                  >
                    <div className="flex items-center gap-2 mb-1">
                      <span className="text-purple-400">{PATTERN_ICONS[name]}</span>
                      <span className="text-xs font-medium text-white capitalize">
                        {name.replace('_', ' ')}
                      </span>
                    </div>
                    <p className="text-[10px] text-slate-500">{pattern.description}</p>
                    <div className="flex gap-1 mt-1">
                      {pattern.agents.slice(0, 3).map(agent => (
                        <span key={agent} className="text-xs" title={AGENT_INFO[agent]?.name}>
                          {AGENT_INFO[agent]?.icon}
                        </span>
                      ))}
                      {pattern.agents.length > 3 && (
                        <span className="text-[10px] text-slate-500">+{pattern.agents.length - 3}</span>
                      )}
                    </div>
                  </button>
                ))}
              </div>
            </div>
          ) : (
            /* Active Chain */
            <div className="space-y-3">
              {/* Progress */}
              <div className="space-y-1">
                <div className="flex justify-between text-xs text-slate-400">
                  <span>Progress</span>
                  <span>{chainSteps.filter(s => s.status === 'completed').length}/{chainSteps.length}</span>
                </div>
                <Progress 
                  value={(chainSteps.filter(s => s.status === 'completed').length / chainSteps.length) * 100} 
                  className="h-2"
                />
              </div>

              {/* Steps */}
              <div className="space-y-2">
                {chainSteps.map((step, index) => (
                  <div
                    key={index}
                    className={`p-2 rounded-lg border ${
                      step.status === 'completed' ? 'bg-green-900/20 border-green-800/50' :
                      step.status === 'active' ? 'bg-purple-900/20 border-purple-800/50' :
                      'bg-slate-800/50 border-slate-700/50'
                    }`}
                  >
                    <div className="flex items-center gap-2">
                      {step.status === 'completed' ? (
                        <CheckCircle2 className="h-4 w-4 text-green-400" />
                      ) : step.status === 'active' ? (
                        <Circle className="h-4 w-4 text-purple-400 animate-pulse" />
                      ) : (
                        <Clock className="h-4 w-4 text-slate-500" />
                      )}
                      <span className="text-xs">{AGENT_INFO[step.agent]?.icon}</span>
                      <span className={`text-xs font-medium ${AGENT_INFO[step.agent]?.color}`}>
                        {AGENT_INFO[step.agent]?.name}
                      </span>
                    </div>
                    <p className="text-[10px] text-slate-400 mt-1 ml-6">{step.task}</p>
                  </div>
                ))}
              </div>

              {/* Actions */}
              <div className="flex gap-2">
                {currentStep && (
                  <Button
                    onClick={executeCurrentStep}
                    disabled={isProcessing}
                    className="flex-1 bg-purple-600 hover:bg-purple-700"
                    size="sm"
                  >
                    {isProcessing ? (
                      <>Processing...</>
                    ) : (
                      <>
                        <Play className="h-3 w-3 mr-1" />
                        Execute Step {currentStep.step_number}
                      </>
                    )}
                  </Button>
                )}
                <Button
                  onClick={resetChain}
                  variant="outline"
                  size="sm"
                  className="border-slate-700"
                >
                  Reset
                </Button>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default OrchestrationPanel;
