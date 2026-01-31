import React, { useState, useEffect } from 'react';
import { 
  Shield, AlertTriangle, AlertCircle, CheckCircle2, Info,
  ChevronDown, ChevronUp, RefreshCw, FileCode, Zap
} from 'lucide-react';
import { Button } from './ui/button';
import { ScrollArea } from './ui/scroll-area';
import { toast } from 'sonner';

const API_URL = process.env.REACT_APP_BACKEND_URL;

const SEVERITY_CONFIG = {
  critical: { icon: AlertTriangle, color: 'text-red-500', bg: 'bg-red-900/20', border: 'border-red-800/50' },
  high: { icon: AlertCircle, color: 'text-orange-500', bg: 'bg-orange-900/20', border: 'border-orange-800/50' },
  medium: { icon: Info, color: 'text-yellow-500', bg: 'bg-yellow-900/20', border: 'border-yellow-800/50' },
  low: { icon: Info, color: 'text-blue-400', bg: 'bg-blue-900/20', border: 'border-blue-800/50' }
};

const SPECIALIST_INFO = {
  drewshibesty: { icon: '🛡️', name: 'Drew Shiesty', title: 'Security & Performance' },
  drewfilmedit: { icon: '🎬', name: 'Drewfilmedit', title: 'Visual & UX' },
  king: { icon: '👑', name: 'King Shadow Reaper', title: 'Architecture' }
};

const CodeReviewPanel = ({ code, language, onAutoFix }) => {
  const [review, setReview] = useState(null);
  const [isReviewing, setIsReviewing] = useState(false);
  const [expanded, setExpanded] = useState(true);
  const [autoReview, setAutoReview] = useState(false);
  const [lastReviewedCode, setLastReviewedCode] = useState('');

  const getAuthHeaders = () => {
    const token = localStorage.getItem('token');
    return token ? { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' } : {};
  };

  // Auto-review on code change (debounced)
  useEffect(() => {
    if (!autoReview || !code || code === lastReviewedCode) return;
    
    const timer = setTimeout(() => {
      runReview();
    }, 2000);
    
    return () => clearTimeout(timer);
  }, [code, autoReview]);

  const runReview = async () => {
    if (!code) {
      toast.error('No code to review');
      return;
    }
    
    setIsReviewing(true);
    try {
      const response = await fetch(`${API_URL}/api/ai/code-review`, {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify({ code, language })
      });
      
      const data = await response.json();
      if (data.success) {
        setReview(data.review);
        setLastReviewedCode(code);
        
        const { summary } = data.review;
        if (summary.critical > 0) {
          toast.error(`🚨 ${summary.critical} critical issues found!`);
        } else if (summary.high > 0) {
          toast.warning(`⚠️ ${summary.high} high severity issues`);
        } else if (summary.total_issues === 0) {
          toast.success('✅ Code looks great!');
        }
      }
    } catch (error) {
      console.error('Review error:', error);
      toast.error('Failed to review code');
    } finally {
      setIsReviewing(false);
    }
  };

  const getScoreColor = (summary) => {
    if (!summary) return 'text-slate-400';
    const score = 100 - (summary.critical * 25 + summary.high * 15 + summary.medium * 5 + summary.low * 2);
    if (score >= 90) return 'text-green-400';
    if (score >= 70) return 'text-yellow-400';
    if (score >= 50) return 'text-orange-400';
    return 'text-red-400';
  };

  const getScore = (summary) => {
    if (!summary) return 100;
    return Math.max(0, 100 - (summary.critical * 25 + summary.high * 15 + summary.medium * 5 + summary.low * 2));
  };

  return (
    <div className="bg-slate-900 border border-slate-800 rounded-lg overflow-hidden">
      {/* Header */}
      <button
        onClick={() => setExpanded(!expanded)}
        className="w-full p-3 flex items-center justify-between bg-slate-800/50 hover:bg-slate-800 transition-colors"
      >
        <div className="flex items-center gap-2">
          <Shield className="h-4 w-4 text-amber-400" />
          <span className="text-sm font-medium text-white">Code Review</span>
          {review && (
            <span className={`text-xs font-bold ${getScoreColor(review.summary)}`}>
              {getScore(review.summary)}%
            </span>
          )}
        </div>
        <div className="flex items-center gap-2">
          {review && (
            <div className="flex gap-1">
              {review.summary.critical > 0 && (
                <span className="text-[10px] bg-red-900/50 text-red-300 px-1.5 rounded">
                  {review.summary.critical} critical
                </span>
              )}
              {review.summary.high > 0 && (
                <span className="text-[10px] bg-orange-900/50 text-orange-300 px-1.5 rounded">
                  {review.summary.high} high
                </span>
              )}
            </div>
          )}
          {expanded ? <ChevronUp className="h-4 w-4 text-slate-400" /> : <ChevronDown className="h-4 w-4 text-slate-400" />}
        </div>
      </button>

      {expanded && (
        <div className="p-3 space-y-3">
          {/* Controls */}
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Button
                onClick={runReview}
                disabled={isReviewing || !code}
                size="sm"
                className="bg-amber-600 hover:bg-amber-700"
              >
                {isReviewing ? (
                  <>
                    <RefreshCw className="h-3 w-3 mr-1 animate-spin" />
                    Reviewing...
                  </>
                ) : (
                  <>
                    <Zap className="h-3 w-3 mr-1" />
                    Review Now
                  </>
                )}
              </Button>
            </div>
            <label className="flex items-center gap-2 text-xs text-slate-400 cursor-pointer">
              <input
                type="checkbox"
                checked={autoReview}
                onChange={(e) => setAutoReview(e.target.checked)}
                className="rounded bg-slate-700 border-slate-600"
              />
              Auto-review
            </label>
          </div>

          {/* Results */}
          {review ? (
            <ScrollArea className="max-h-64">
              <div className="space-y-3">
                {/* Summary */}
                <div className="grid grid-cols-4 gap-2">
                  <div className="bg-red-900/20 p-2 rounded text-center">
                    <div className="text-lg font-bold text-red-400">{review.summary.critical}</div>
                    <div className="text-[10px] text-red-300">Critical</div>
                  </div>
                  <div className="bg-orange-900/20 p-2 rounded text-center">
                    <div className="text-lg font-bold text-orange-400">{review.summary.high}</div>
                    <div className="text-[10px] text-orange-300">High</div>
                  </div>
                  <div className="bg-yellow-900/20 p-2 rounded text-center">
                    <div className="text-lg font-bold text-yellow-400">{review.summary.medium}</div>
                    <div className="text-[10px] text-yellow-300">Medium</div>
                  </div>
                  <div className="bg-blue-900/20 p-2 rounded text-center">
                    <div className="text-lg font-bold text-blue-400">{review.summary.low}</div>
                    <div className="text-[10px] text-blue-300">Low</div>
                  </div>
                </div>

                {/* Specialists */}
                {Object.entries(review.specialists).map(([id, specialist]) => (
                  <div key={id} className="bg-slate-800/50 rounded-lg p-2">
                    <div className="flex items-center gap-2 mb-2">
                      <span className="text-lg">{SPECIALIST_INFO[id]?.icon}</span>
                      <div>
                        <div className="text-xs font-medium text-white">{SPECIALIST_INFO[id]?.name}</div>
                        <div className="text-[10px] text-slate-400">{SPECIALIST_INFO[id]?.title}</div>
                      </div>
                      <div className="ml-auto">
                        {specialist.issues.length === 0 ? (
                          <CheckCircle2 className="h-4 w-4 text-green-400" />
                        ) : (
                          <span className="text-xs text-slate-400">{specialist.issues.length} issues</span>
                        )}
                      </div>
                    </div>
                    
                    {specialist.issues.length > 0 && (
                      <div className="space-y-1 ml-7">
                        {specialist.issues.map((issue, i) => {
                          const config = SEVERITY_CONFIG[issue.severity];
                          const Icon = config.icon;
                          return (
                            <div key={i} className={`p-1.5 rounded ${config.bg} ${config.border} border`}>
                              <div className="flex items-center gap-1">
                                <Icon className={`h-3 w-3 ${config.color}`} />
                                <span className="text-[10px] font-medium text-white">{issue.name}</span>
                              </div>
                              <p className="text-[10px] text-slate-400 mt-0.5">{issue.message}</p>
                            </div>
                          );
                        })}
                      </div>
                    )}
                  </div>
                ))}

                {/* Recommendations */}
                {review.recommendations.length > 0 && (
                  <div className="space-y-1">
                    <div className="text-xs text-slate-400 font-medium">Recommendations</div>
                    {review.recommendations.map((rec, i) => (
                      <div key={i} className="flex items-start gap-2 p-2 bg-slate-800/30 rounded">
                        <span className="text-sm">{SPECIALIST_INFO[rec.agent]?.icon || '💡'}</span>
                        <p className="text-xs text-slate-300">{rec.message}</p>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </ScrollArea>
          ) : (
            <div className="text-center py-6 text-slate-500">
              <FileCode className="h-8 w-8 mx-auto mb-2 opacity-50" />
              <p className="text-xs">Click "Review Now" to analyze your code</p>
              <p className="text-[10px] mt-1">Or enable auto-review for continuous feedback</p>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default CodeReviewPanel;
