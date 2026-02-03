import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { 
  Shield, ShieldAlert, ShieldCheck, Activity, AlertTriangle, 
  Eye, Zap, TrendingUp, TrendingDown, Circle
} from 'lucide-react';
import { securityAPI } from '../services/aiService';

const SecurityHUD = () => {
  const navigate = useNavigate();
  const [health, setHealth] = useState(null);
  const [metrics, setMetrics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [pulse, setPulse] = useState(false);

  useEffect(() => {
    fetchSecurityData();
    const interval = setInterval(fetchSecurityData, 30000); // Refresh every 30s
    return () => clearInterval(interval);
  }, []);

  // Pulse animation on data refresh
  useEffect(() => {
    if (!loading) {
      setPulse(true);
      const timer = setTimeout(() => setPulse(false), 1000);
      return () => clearTimeout(timer);
    }
  }, [metrics?.requests_total]);

  const fetchSecurityData = async () => {
    try {
      const [healthRes, metricsRes] = await Promise.all([
        securityAPI.getHealth(),
        securityAPI.getMetrics()
      ]);
      setHealth(healthRes);
      setMetrics(metricsRes);
    } catch (error) {
      console.error('Security HUD fetch error:', error);
    } finally {
      setLoading(false);
    }
  };

  const getHealthColor = (score) => {
    if (score >= 90) return { bg: 'from-emerald-500 to-green-600', text: 'text-emerald-400', glow: 'shadow-emerald-500/50' };
    if (score >= 70) return { bg: 'from-amber-500 to-yellow-600', text: 'text-amber-400', glow: 'shadow-amber-500/50' };
    if (score >= 50) return { bg: 'from-orange-500 to-red-600', text: 'text-orange-400', glow: 'shadow-orange-500/50' };
    return { bg: 'from-red-500 to-red-700', text: 'text-red-400', glow: 'shadow-red-500/50' };
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'healthy': return <ShieldCheck className="h-4 w-4" />;
      case 'warning': return <Shield className="h-4 w-4" />;
      case 'degraded': return <ShieldAlert className="h-4 w-4" />;
      case 'critical': return <ShieldAlert className="h-4 w-4 animate-pulse" />;
      default: return <Shield className="h-4 w-4" />;
    }
  };

  if (loading) {
    return (
      <div className="flex items-center gap-2 px-3 py-1.5 bg-slate-800/50 rounded-lg border border-slate-700">
        <div className="h-4 w-4 rounded-full bg-slate-600 animate-pulse" />
        <span className="text-xs text-slate-500">Loading...</span>
      </div>
    );
  }

  const healthScore = health?.health_score ?? 100;
  const colors = getHealthColor(healthScore);
  const alertCount = health?.alerts?.length ?? 0;
  const threatCount = metrics?.threats_detected ?? 0;

  return (
    <div 
      onClick={() => navigate('/security')}
      className={`
        group relative flex items-center gap-3 px-3 py-1.5 
        bg-gradient-to-r from-slate-900/90 to-slate-800/90 
        rounded-lg border border-slate-700/50 cursor-pointer
        hover:border-purple-500/50 hover:shadow-lg hover:shadow-purple-500/20
        transition-all duration-300
        ${pulse ? 'ring-2 ring-purple-500/50 ring-offset-1 ring-offset-slate-900' : ''}
      `}
    >
      {/* Live indicator */}
      <div className="absolute -top-1 -right-1 flex items-center gap-1">
        <span className="relative flex h-2 w-2">
          <span className={`animate-ping absolute inline-flex h-full w-full rounded-full ${colors.text} opacity-75`}></span>
          <span className={`relative inline-flex rounded-full h-2 w-2 bg-gradient-to-r ${colors.bg}`}></span>
        </span>
      </div>

      {/* Shield Icon with Health Indicator */}
      <div className={`relative p-1.5 rounded-md bg-gradient-to-br ${colors.bg} ${colors.glow} shadow-lg`}>
        {getStatusIcon(health?.status)}
        
        {/* Mini health bar */}
        <div className="absolute -bottom-0.5 left-0.5 right-0.5 h-0.5 bg-black/30 rounded-full overflow-hidden">
          <div 
            className="h-full bg-white/80 transition-all duration-500"
            style={{ width: `${healthScore}%` }}
          />
        </div>
      </div>

      {/* Stats */}
      <div className="flex flex-col">
        <div className="flex items-center gap-2">
          <span className={`text-sm font-bold ${colors.text}`}>{healthScore}</span>
          <span className="text-[10px] text-slate-500 uppercase tracking-wider">Health</span>
        </div>
        
        <div className="flex items-center gap-2 text-[10px]">
          {/* Requests */}
          <div className="flex items-center gap-1 text-slate-400">
            <Activity className="h-2.5 w-2.5" />
            <span>{metrics?.requests_total || 0}</span>
          </div>
          
          {/* Threats */}
          {threatCount > 0 && (
            <div className="flex items-center gap-1 text-amber-400">
              <Zap className="h-2.5 w-2.5" />
              <span>{threatCount}</span>
            </div>
          )}
          
          {/* Alerts */}
          {alertCount > 0 && (
            <div className="flex items-center gap-1 text-red-400 animate-pulse">
              <AlertTriangle className="h-2.5 w-2.5" />
              <span>{alertCount}</span>
            </div>
          )}
        </div>
      </div>

      {/* Hover tooltip */}
      <div className="absolute bottom-full left-1/2 -translate-x-1/2 mb-2 px-3 py-2 bg-slate-900 rounded-lg border border-slate-700 opacity-0 group-hover:opacity-100 transition-opacity duration-200 pointer-events-none whitespace-nowrap z-50">
        <div className="flex items-center gap-2 text-xs">
          <Eye className="h-3 w-3 text-purple-400" />
          <span className="text-slate-300">Click for Security Dashboard</span>
        </div>
        <div className="absolute top-full left-1/2 -translate-x-1/2 -mt-1 border-4 border-transparent border-t-slate-700"></div>
      </div>
    </div>
  );
};

export default SecurityHUD;
