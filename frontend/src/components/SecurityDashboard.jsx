import React, { useState, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { 
  Shield, ShieldCheck, ShieldAlert, ShieldOff, Activity, AlertTriangle,
  Zap, Eye, Lock, Unlock, Globe, Server, Database, Cpu, 
  TrendingUp, TrendingDown, BarChart3, PieChart, RefreshCw,
  Ban, CheckCircle, XCircle, Clock, Users, FileWarning,
  Terminal, Code, Bug, Skull, Crown, ArrowLeft, Wifi,
  AlertCircle, Info, ChevronDown, ChevronUp, Search, Filter,
  Download, Trash2, Plus, ExternalLink
} from 'lucide-react';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { ScrollArea } from './ui/scroll-area';
import { toast } from 'sonner';
import { securityAPI } from '../services/aiService';

// Animated background grid
const GridBackground = () => (
  <div className="absolute inset-0 overflow-hidden pointer-events-none">
    <div className="absolute inset-0 bg-[linear-gradient(to_right,#1e293b_1px,transparent_1px),linear-gradient(to_bottom,#1e293b_1px,transparent_1px)] bg-[size:4rem_4rem] opacity-20" />
    <div className="absolute inset-0 bg-gradient-to-br from-purple-900/10 via-transparent to-cyan-900/10" />
    {/* Animated scan line */}
    <div className="absolute inset-0 overflow-hidden">
      <div className="absolute h-px w-full bg-gradient-to-r from-transparent via-purple-500/50 to-transparent animate-scan" />
    </div>
  </div>
);

// Health Score Gauge
const HealthGauge = ({ score, status }) => {
  const getColor = (s) => {
    if (s >= 90) return '#10b981';
    if (s >= 70) return '#f59e0b';
    if (s >= 50) return '#f97316';
    return '#ef4444';
  };
  
  const color = getColor(score);
  const circumference = 2 * Math.PI * 45;
  const offset = circumference - (score / 100) * circumference;

  return (
    <div className="relative w-40 h-40">
      <svg className="w-full h-full transform -rotate-90">
        {/* Background circle */}
        <circle
          cx="80"
          cy="80"
          r="45"
          fill="none"
          stroke="#1e293b"
          strokeWidth="10"
        />
        {/* Progress circle */}
        <circle
          cx="80"
          cy="80"
          r="45"
          fill="none"
          stroke={color}
          strokeWidth="10"
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          className="transition-all duration-1000 ease-out"
          style={{ filter: `drop-shadow(0 0 8px ${color})` }}
        />
      </svg>
      {/* Center content */}
      <div className="absolute inset-0 flex flex-col items-center justify-center">
        <span className="text-4xl font-bold text-white">{score}</span>
        <span className="text-xs text-slate-400 uppercase tracking-wider">{status}</span>
      </div>
    </div>
  );
};

// Metric Card
const MetricCard = ({ icon: Icon, label, value, trend, color = 'purple' }) => {
  const colors = {
    purple: 'from-purple-500/20 to-purple-600/10 border-purple-500/30 text-purple-400',
    blue: 'from-blue-500/20 to-blue-600/10 border-blue-500/30 text-blue-400',
    green: 'from-emerald-500/20 to-emerald-600/10 border-emerald-500/30 text-emerald-400',
    red: 'from-red-500/20 to-red-600/10 border-red-500/30 text-red-400',
    amber: 'from-amber-500/20 to-amber-600/10 border-amber-500/30 text-amber-400',
  };

  return (
    <div className={`relative p-4 rounded-xl bg-gradient-to-br ${colors[color]} border backdrop-blur-sm`}>
      <div className="flex items-start justify-between">
        <div>
          <p className="text-xs text-slate-400 uppercase tracking-wider mb-1">{label}</p>
          <p className="text-2xl font-bold text-white">{value}</p>
        </div>
        <Icon className={`h-5 w-5 ${colors[color].split(' ').pop()}`} />
      </div>
      {trend !== undefined && (
        <div className={`flex items-center gap-1 mt-2 text-xs ${trend >= 0 ? 'text-emerald-400' : 'text-red-400'}`}>
          {trend >= 0 ? <TrendingUp className="h-3 w-3" /> : <TrendingDown className="h-3 w-3" />}
          <span>{Math.abs(trend)}% from last hour</span>
        </div>
      )}
    </div>
  );
};

// Alert Item
const AlertItem = ({ alert }) => {
  const severityColors = {
    critical: 'bg-red-500/20 border-red-500/50 text-red-400',
    high: 'bg-orange-500/20 border-orange-500/50 text-orange-400',
    medium: 'bg-amber-500/20 border-amber-500/50 text-amber-400',
    low: 'bg-blue-500/20 border-blue-500/50 text-blue-400',
  };

  const severityIcons = {
    critical: <Skull className="h-4 w-4" />,
    high: <AlertTriangle className="h-4 w-4" />,
    medium: <AlertCircle className="h-4 w-4" />,
    low: <Info className="h-4 w-4" />,
  };

  return (
    <div className={`p-3 rounded-lg border ${severityColors[alert.severity] || severityColors.medium}`}>
      <div className="flex items-start gap-3">
        <div className="mt-0.5">{severityIcons[alert.severity]}</div>
        <div className="flex-1">
          <p className="font-medium text-white text-sm">{alert.type?.replace(/_/g, ' ').toUpperCase()}</p>
          <p className="text-xs text-slate-400 mt-1">{alert.message}</p>
          {alert.recommendation && (
            <p className="text-xs text-slate-500 mt-2 italic">💡 {alert.recommendation}</p>
          )}
        </div>
      </div>
    </div>
  );
};

// Blocked IP Row
const BlockedIPRow = ({ ip, info, onUnblock }) => (
  <div className="flex items-center justify-between p-3 bg-slate-800/50 rounded-lg border border-slate-700/50">
    <div className="flex items-center gap-3">
      <Ban className="h-4 w-4 text-red-400" />
      <div>
        <p className="font-mono text-sm text-white">{ip}</p>
        <p className="text-xs text-slate-400">{info.reason}</p>
      </div>
    </div>
    <div className="flex items-center gap-2">
      {info.expires && (
        <span className="text-xs text-slate-500">
          <Clock className="h-3 w-3 inline mr-1" />
          {new Date(info.expires).toLocaleDateString()}
        </span>
      )}
      <Button
        variant="ghost"
        size="sm"
        onClick={() => onUnblock(ip)}
        className="h-7 text-xs text-slate-400 hover:text-green-400"
      >
        <Unlock className="h-3 w-3 mr-1" />
        Unblock
      </Button>
    </div>
  </div>
);

// Audit Log Entry
const AuditLogEntry = ({ log }) => {
  const severityColors = {
    critical: 'text-red-400 bg-red-500/10',
    high: 'text-orange-400 bg-orange-500/10',
    warning: 'text-amber-400 bg-amber-500/10',
    info: 'text-blue-400 bg-blue-500/10',
  };

  return (
    <div className="flex items-start gap-3 p-2 hover:bg-slate-800/50 rounded transition-colors">
      <div className={`px-2 py-0.5 rounded text-[10px] uppercase font-medium ${severityColors[log.severity] || severityColors.info}`}>
        {log.severity}
      </div>
      <div className="flex-1 min-w-0">
        <p className="text-sm text-white truncate">{log.event_type?.replace(/_/g, ' ')}</p>
        <p className="text-xs text-slate-500 truncate">
          {log.ip && <span className="font-mono">{log.ip}</span>}
          {log.details?.username && <span> • {log.details.username}</span>}
        </p>
      </div>
      <span className="text-[10px] text-slate-600 whitespace-nowrap">
        {new Date(log.timestamp).toLocaleTimeString()}
      </span>
    </div>
  );
};

// Main Security Dashboard Component
const SecurityDashboard = () => {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [dashboard, setDashboard] = useState(null);
  const [auditLogs, setAuditLogs] = useState([]);
  const [blockedIPs, setBlockedIPs] = useState([]);
  const [activeTab, setActiveTab] = useState('overview');
  const [logFilter, setLogFilter] = useState('all');
  const [searchTerm, setSearchTerm] = useState('');
  const [newBlockIP, setNewBlockIP] = useState('');

  const fetchData = useCallback(async () => {
    try {
      const [dashRes, logsRes, ipsRes] = await Promise.all([
        securityAPI.getDashboard(),
        securityAPI.getAuditLog(100),
        securityAPI.getBlockedIPs()
      ]);
      
      setDashboard(dashRes);
      setAuditLogs(logsRes.logs || []);
      setBlockedIPs(ipsRes.blocked_ips || []);
    } catch (error) {
      console.error('Dashboard fetch error:', error);
      toast.error('Failed to load security data');
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  }, []);

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 30000);
    return () => clearInterval(interval);
  }, [fetchData]);

  const handleRefresh = () => {
    setRefreshing(true);
    fetchData();
  };

  const handleBlockIP = async () => {
    if (!newBlockIP.trim()) return;
    
    try {
      await securityAPI.blockIP(newBlockIP, 'manual_block', 24);
      toast.success(`IP ${newBlockIP} blocked for 24 hours`);
      setNewBlockIP('');
      fetchData();
    } catch (error) {
      toast.error('Failed to block IP');
    }
  };

  const handleUnblockIP = async (ip) => {
    try {
      await securityAPI.unblockIP(ip);
      toast.success(`IP ${ip} unblocked`);
      fetchData();
    } catch (error) {
      toast.error('Failed to unblock IP');
    }
  };

  const filteredLogs = auditLogs.filter(log => {
    if (logFilter !== 'all' && log.severity !== logFilter) return false;
    if (searchTerm && !JSON.stringify(log).toLowerCase().includes(searchTerm.toLowerCase())) return false;
    return true;
  });

  if (loading) {
    return (
      <div className="min-h-screen bg-slate-950 flex items-center justify-center">
        <div className="flex flex-col items-center gap-4">
          <div className="relative">
            <Shield className="h-16 w-16 text-purple-500 animate-pulse" />
            <div className="absolute inset-0 h-16 w-16 border-4 border-purple-500/30 rounded-full animate-ping" />
          </div>
          <p className="text-slate-400 animate-pulse">Initializing Security Systems...</p>
        </div>
      </div>
    );
  }

  const health = dashboard?.health || {};
  const metrics = dashboard?.metrics || {};

  return (
    <div className="min-h-screen bg-slate-950 text-white relative overflow-hidden">
      <GridBackground />
      
      <div className="relative z-10">
        {/* Header */}
        <header className="border-b border-slate-800/50 bg-slate-900/80 backdrop-blur-xl sticky top-0 z-20">
          <div className="container mx-auto px-6 py-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-4">
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => navigate('/')}
                  className="text-slate-400 hover:text-white"
                >
                  <ArrowLeft className="h-4 w-4 mr-2" />
                  Back
                </Button>
                <div className="h-6 w-px bg-slate-700" />
                <div className="flex items-center gap-3">
                  <div className="p-2 rounded-lg bg-gradient-to-br from-purple-500 to-pink-600 shadow-lg shadow-purple-500/25">
                    <Shield className="h-6 w-6" />
                  </div>
                  <div>
                    <h1 className="text-xl font-bold bg-gradient-to-r from-purple-400 to-pink-400 bg-clip-text text-transparent">
                      Shadow Citadel Security
                    </h1>
                    <p className="text-xs text-slate-500">Real-time threat monitoring & protection</p>
                  </div>
                </div>
              </div>
              
              <div className="flex items-center gap-3">
                {/* Live indicator */}
                <div className="flex items-center gap-2 px-3 py-1.5 bg-emerald-500/10 border border-emerald-500/30 rounded-full">
                  <span className="relative flex h-2 w-2">
                    <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                    <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-500"></span>
                  </span>
                  <span className="text-xs text-emerald-400 font-medium">LIVE</span>
                </div>
                
                <Button
                  variant="outline"
                  size="sm"
                  onClick={handleRefresh}
                  disabled={refreshing}
                  className="border-slate-700"
                >
                  <RefreshCw className={`h-4 w-4 mr-2 ${refreshing ? 'animate-spin' : ''}`} />
                  Refresh
                </Button>
              </div>
            </div>

            {/* Tab Navigation */}
            <div className="flex gap-1 mt-4">
              {['overview', 'threats', 'blocked', 'audit'].map(tab => (
                <button
                  key={tab}
                  onClick={() => setActiveTab(tab)}
                  className={`px-4 py-2 text-sm font-medium rounded-lg transition-all ${
                    activeTab === tab
                      ? 'bg-purple-500/20 text-purple-400 border border-purple-500/30'
                      : 'text-slate-400 hover:text-white hover:bg-slate-800/50'
                  }`}
                >
                  {tab.charAt(0).toUpperCase() + tab.slice(1)}
                </button>
              ))}
            </div>
          </div>
        </header>

        {/* Main Content */}
        <main className="container mx-auto px-6 py-8">
          {activeTab === 'overview' && (
            <div className="space-y-8">
              {/* Top Section - Health & Stats */}
              <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
                {/* Health Gauge */}
                <div className="lg:col-span-1 flex flex-col items-center justify-center p-6 bg-slate-900/50 rounded-2xl border border-slate-800/50 backdrop-blur-sm">
                  <HealthGauge score={health.health_score || 100} status={health.status || 'healthy'} />
                  <p className="text-xs text-slate-500 mt-4">AI Guardian Status</p>
                </div>

                {/* Metric Cards */}
                <div className="lg:col-span-3 grid grid-cols-2 md:grid-cols-4 gap-4">
                  <MetricCard
                    icon={Activity}
                    label="Total Requests"
                    value={metrics.requests_total || 0}
                    color="blue"
                  />
                  <MetricCard
                    icon={Ban}
                    label="Blocked"
                    value={metrics.requests_blocked || 0}
                    color="red"
                  />
                  <MetricCard
                    icon={Zap}
                    label="Threats"
                    value={metrics.threats_detected || 0}
                    color="amber"
                  />
                  <MetricCard
                    icon={Users}
                    label="Auth Failures"
                    value={metrics.auth_failures || 0}
                    color="purple"
                  />
                </div>
              </div>

              {/* Alerts Section */}
              {health.alerts?.length > 0 && (
                <div className="p-6 bg-slate-900/50 rounded-2xl border border-slate-800/50 backdrop-blur-sm">
                  <div className="flex items-center gap-2 mb-4">
                    <AlertTriangle className="h-5 w-5 text-amber-400" />
                    <h2 className="text-lg font-semibold">Active Alerts</h2>
                    <span className="px-2 py-0.5 bg-amber-500/20 text-amber-400 text-xs rounded-full">
                      {health.alerts.length}
                    </span>
                  </div>
                  <div className="grid gap-3">
                    {health.alerts.map((alert, idx) => (
                      <AlertItem key={idx} alert={alert} />
                    ))}
                  </div>
                </div>
              )}

              {/* Quick Stats Grid */}
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div className="p-4 bg-slate-900/50 rounded-xl border border-slate-800/50">
                  <div className="flex items-center gap-2 text-slate-400 text-xs mb-2">
                    <Clock className="h-3 w-3" />
                    Uptime
                  </div>
                  <p className="text-xl font-bold text-white">
                    {Math.floor((metrics.uptime_seconds || 0) / 3600)}h {Math.floor(((metrics.uptime_seconds || 0) % 3600) / 60)}m
                  </p>
                </div>
                <div className="p-4 bg-slate-900/50 rounded-xl border border-slate-800/50">
                  <div className="flex items-center gap-2 text-slate-400 text-xs mb-2">
                    <BarChart3 className="h-3 w-3" />
                    Block Rate
                  </div>
                  <p className="text-xl font-bold text-white">{metrics.block_rate || 0}%</p>
                </div>
                <div className="p-4 bg-slate-900/50 rounded-xl border border-slate-800/50">
                  <div className="flex items-center gap-2 text-slate-400 text-xs mb-2">
                    <Lock className="h-3 w-3" />
                    Auth Attempts
                  </div>
                  <p className="text-xl font-bold text-white">{metrics.auth_attempts || 0}</p>
                </div>
                <div className="p-4 bg-slate-900/50 rounded-xl border border-slate-800/50">
                  <div className="flex items-center gap-2 text-slate-400 text-xs mb-2">
                    <Cpu className="h-3 w-3" />
                    AI Requests
                  </div>
                  <p className="text-xl font-bold text-white">{metrics.ai_requests || 0}</p>
                </div>
              </div>

              {/* Recent Activity */}
              <div className="p-6 bg-slate-900/50 rounded-2xl border border-slate-800/50 backdrop-blur-sm">
                <div className="flex items-center justify-between mb-4">
                  <div className="flex items-center gap-2">
                    <Terminal className="h-5 w-5 text-purple-400" />
                    <h2 className="text-lg font-semibold">Recent Activity</h2>
                  </div>
                  <Button variant="ghost" size="sm" onClick={() => setActiveTab('audit')}>
                    View All <ExternalLink className="h-3 w-3 ml-1" />
                  </Button>
                </div>
                <ScrollArea className="h-64">
                  <div className="space-y-1">
                    {auditLogs.slice(0, 10).map((log, idx) => (
                      <AuditLogEntry key={idx} log={log} />
                    ))}
                    {auditLogs.length === 0 && (
                      <p className="text-center text-slate-500 py-8">No recent activity</p>
                    )}
                  </div>
                </ScrollArea>
              </div>
            </div>
          )}

          {activeTab === 'threats' && (
            <div className="space-y-6">
              <div className="flex items-center justify-between">
                <h2 className="text-xl font-semibold flex items-center gap-2">
                  <Zap className="h-5 w-5 text-amber-400" />
                  Threat Detection
                </h2>
              </div>

              {health.alerts?.length > 0 ? (
                <div className="grid gap-4">
                  {health.alerts.map((alert, idx) => (
                    <AlertItem key={idx} alert={alert} />
                  ))}
                </div>
              ) : (
                <div className="text-center py-16 bg-slate-900/50 rounded-2xl border border-slate-800/50">
                  <ShieldCheck className="h-16 w-16 mx-auto text-emerald-400 mb-4" />
                  <h3 className="text-xl font-semibold text-white mb-2">All Clear</h3>
                  <p className="text-slate-400">No active threats detected. System is secure.</p>
                </div>
              )}

              {/* Threat Stats */}
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <MetricCard icon={FileWarning} label="Total Threats" value={metrics.threats_detected || 0} color="amber" />
                <MetricCard icon={Bug} label="Blocked Attacks" value={metrics.requests_blocked || 0} color="red" />
                <MetricCard icon={Shield} label="Protection Rate" value={`${100 - (metrics.block_rate || 0)}%`} color="green" />
              </div>
            </div>
          )}

          {activeTab === 'blocked' && (
            <div className="space-y-6">
              <div className="flex items-center justify-between">
                <h2 className="text-xl font-semibold flex items-center gap-2">
                  <Ban className="h-5 w-5 text-red-400" />
                  Blocked IPs
                </h2>
                <div className="flex items-center gap-2">
                  <Input
                    placeholder="Enter IP to block..."
                    value={newBlockIP}
                    onChange={(e) => setNewBlockIP(e.target.value)}
                    className="w-48 bg-slate-800 border-slate-700"
                  />
                  <Button onClick={handleBlockIP} className="bg-red-600 hover:bg-red-700">
                    <Plus className="h-4 w-4 mr-1" />
                    Block
                  </Button>
                </div>
              </div>

              {blockedIPs.length > 0 ? (
                <div className="grid gap-3">
                  {blockedIPs.map((item, idx) => (
                    <BlockedIPRow
                      key={idx}
                      ip={item.ip}
                      info={item}
                      onUnblock={handleUnblockIP}
                    />
                  ))}
                </div>
              ) : (
                <div className="text-center py-16 bg-slate-900/50 rounded-2xl border border-slate-800/50">
                  <Globe className="h-16 w-16 mx-auto text-slate-600 mb-4" />
                  <h3 className="text-xl font-semibold text-white mb-2">No Blocked IPs</h3>
                  <p className="text-slate-400">All traffic is currently allowed.</p>
                </div>
              )}
            </div>
          )}

          {activeTab === 'audit' && (
            <div className="space-y-6">
              <div className="flex items-center justify-between flex-wrap gap-4">
                <h2 className="text-xl font-semibold flex items-center gap-2">
                  <Terminal className="h-5 w-5 text-purple-400" />
                  Audit Log
                </h2>
                <div className="flex items-center gap-2">
                  <div className="relative">
                    <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-slate-500" />
                    <Input
                      placeholder="Search logs..."
                      value={searchTerm}
                      onChange={(e) => setSearchTerm(e.target.value)}
                      className="pl-9 w-48 bg-slate-800 border-slate-700"
                    />
                  </div>
                  <select
                    value={logFilter}
                    onChange={(e) => setLogFilter(e.target.value)}
                    className="px-3 py-2 bg-slate-800 border border-slate-700 rounded-lg text-sm text-white"
                  >
                    <option value="all">All Severity</option>
                    <option value="critical">Critical</option>
                    <option value="high">High</option>
                    <option value="warning">Warning</option>
                    <option value="info">Info</option>
                  </select>
                </div>
              </div>

              <div className="bg-slate-900/50 rounded-2xl border border-slate-800/50 overflow-hidden">
                <ScrollArea className="h-[600px]">
                  <div className="divide-y divide-slate-800/50">
                    {filteredLogs.map((log, idx) => (
                      <AuditLogEntry key={idx} log={log} />
                    ))}
                    {filteredLogs.length === 0 && (
                      <p className="text-center text-slate-500 py-16">No logs found</p>
                    )}
                  </div>
                </ScrollArea>
              </div>

              <p className="text-xs text-slate-500 text-center">
                Showing {filteredLogs.length} of {auditLogs.length} entries
              </p>
            </div>
          )}
        </main>
      </div>

      <style jsx>{`
        @keyframes scan {
          0% { transform: translateY(-100%); }
          100% { transform: translateY(100vh); }
        }
        .animate-scan {
          animation: scan 3s linear infinite;
        }
      `}</style>
    </div>
  );
};

export default SecurityDashboard;
