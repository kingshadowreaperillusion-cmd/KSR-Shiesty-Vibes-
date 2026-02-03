import React, { useState, useEffect, useRef } from 'react';
import { 
  Calendar, GitBranch, Layers, Code, Database, 
  Globe, Zap, Link2, Eye, ChevronRight, Filter,
  Clock, Sparkles, ArrowRight, ExternalLink,
  FolderOpen, FileCode, X
} from 'lucide-react';
import { Button } from './ui/button';
import { Badge } from './ui/badge';
import { Card, CardContent } from './ui/card';
import { Dialog, DialogContent, DialogHeader, DialogTitle } from './ui/dialog';
import { ScrollArea } from './ui/scroll-area';
import { Tabs, TabsList, TabsTrigger } from './ui/tabs';
import { toast } from 'sonner';
import api from '../services/api';

// Tech stack icons mapping
const TECH_ICONS = {
  react: '⚛️',
  vue: '💚',
  angular: '🅰️',
  javascript: '🟨',
  typescript: '🔷',
  python: '🐍',
  node: '💚',
  fastapi: '⚡',
  mongodb: '🍃',
  postgresql: '🐘',
  html: '🌐',
  css: '🎨',
  default: '📦'
};

// Connection line colors
const CONNECTION_COLORS = [
  '#8b5cf6', '#ec4899', '#06b6d4', '#22c55e', '#f59e0b'
];

const ProjectTimeline = ({ isOpen, onClose, onProjectSelect }) => {
  const [projects, setProjects] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedProject, setSelectedProject] = useState(null);
  const [viewMode, setViewMode] = useState('timeline'); // timeline, grid, connections
  const [filter, setFilter] = useState('all');
  const canvasRef = useRef(null);

  useEffect(() => {
    if (isOpen) {
      loadProjects();
    }
  }, [isOpen]);

  // Load projects from memory service
  const loadProjects = async () => {
    setLoading(true);
    try {
      // Get from both regular projects and memory
      const [projectsRes, memoryRes] = await Promise.all([
        api.get('/api/projects').catch(() => ({ data: { projects: [] } })),
        api.get('/api/memory/history?limit=50').catch(() => ({ data: { projects: [] } }))
      ]);

      // Merge and dedupe
      const regularProjects = projectsRes.data.projects || projectsRes.data || [];
      const memoryProjects = memoryRes.data.projects || [];
      
      // Create a map of projects with memory data enriched
      const projectMap = new Map();
      
      regularProjects.forEach(p => {
        projectMap.set(p.id || p._id, {
          id: p.id || p._id,
          name: p.name,
          language: p.language,
          created_at: p.created_at,
          updated_at: p.updated_at,
          files: p.files || [],
          description: p.description || '',
          tech_stack: {},
          connections: [],
          tags: []
        });
      });

      // Enrich with memory data
      memoryProjects.forEach(m => {
        if (projectMap.has(m.project_id)) {
          const existing = projectMap.get(m.project_id);
          existing.tech_stack = m.tech_stack || {};
          existing.connections = m.connections || [];
          existing.tags = m.tags || [];
          existing.original_intent = m.original_intent;
          existing.ai_summary = m.ai_summary;
        } else {
          projectMap.set(m.project_id, {
            id: m.project_id,
            name: m.project_name,
            created_at: m.created_at,
            tech_stack: m.tech_stack || {},
            connections: m.connections || [],
            tags: m.tags || [],
            original_intent: m.original_intent,
            description: m.description
          });
        }
      });

      // Convert to array and sort by date
      const allProjects = Array.from(projectMap.values())
        .sort((a, b) => new Date(b.created_at) - new Date(a.created_at));

      setProjects(allProjects);
    } catch (error) {
      console.error('Failed to load projects:', error);
      // Don't show error toast for empty results - it's expected for new users
    } finally {
      setLoading(false);
    }
  };

  // Get tech icon
  const getTechIcon = (tech) => {
    if (!tech) return TECH_ICONS.default;
    const key = tech.toLowerCase();
    return TECH_ICONS[key] || TECH_ICONS.default;
  };

  // Format date
  const formatDate = (dateStr) => {
    if (!dateStr) return 'Unknown';
    const date = new Date(dateStr);
    return date.toLocaleDateString('en-US', { 
      month: 'short', 
      day: 'numeric',
      year: 'numeric'
    });
  };

  // Get relative time
  const getRelativeTime = (dateStr) => {
    if (!dateStr) return '';
    const date = new Date(dateStr);
    const now = new Date();
    const diff = now - date;
    const days = Math.floor(diff / (1000 * 60 * 60 * 24));
    
    if (days === 0) return 'Today';
    if (days === 1) return 'Yesterday';
    if (days < 7) return `${days} days ago`;
    if (days < 30) return `${Math.floor(days / 7)} weeks ago`;
    return `${Math.floor(days / 30)} months ago`;
  };

  // Group projects by month
  const groupByMonth = () => {
    const groups = {};
    projects.forEach(p => {
      const date = new Date(p.created_at);
      const key = `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}`;
      const label = date.toLocaleDateString('en-US', { month: 'long', year: 'numeric' });
      
      if (!groups[key]) {
        groups[key] = { label, projects: [] };
      }
      groups[key].projects.push(p);
    });
    return Object.entries(groups).sort((a, b) => b[0].localeCompare(a[0]));
  };

  // Filter projects
  const filteredProjects = projects.filter(p => {
    if (filter === 'all') return true;
    if (filter === 'connected') return p.connections && p.connections.length > 0;
    if (filter === 'recent') {
      const date = new Date(p.created_at);
      const weekAgo = new Date();
      weekAgo.setDate(weekAgo.getDate() - 7);
      return date > weekAgo;
    }
    return true;
  });

  // Render timeline view
  const renderTimeline = () => {
    const grouped = groupByMonth();
    
    return (
      <div className="relative">
        {/* Timeline line */}
        <div className="absolute left-6 top-0 bottom-0 w-0.5 bg-gradient-to-b from-purple-500 via-pink-500 to-orange-500" />
        
        <div className="space-y-8">
          {grouped.map(([key, group]) => (
            <div key={key}>
              {/* Month header */}
              <div className="flex items-center gap-3 mb-4">
                <div className="w-12 h-12 rounded-full bg-gradient-to-br from-purple-600 to-pink-600 flex items-center justify-center z-10">
                  <Calendar className="h-5 w-5 text-white" />
                </div>
                <h3 className="text-lg font-bold text-white">{group.label}</h3>
                <Badge variant="outline" className="text-slate-400">
                  {group.projects.length} projects
                </Badge>
              </div>
              
              {/* Projects */}
              <div className="ml-16 space-y-3">
                {group.projects.map((project, idx) => (
                  <div
                    key={project.id}
                    onClick={() => setSelectedProject(project)}
                    className="group relative p-4 rounded-lg bg-slate-900/50 border border-slate-800 hover:border-purple-500/50 hover:bg-slate-800/50 cursor-pointer transition-all duration-300"
                    style={{
                      animationDelay: `${idx * 50}ms`
                    }}
                  >
                    {/* Connection indicator */}
                    {project.connections?.length > 0 && (
                      <div className="absolute -left-10 top-1/2 -translate-y-1/2 w-6 h-6 rounded-full bg-purple-500/20 border border-purple-500 flex items-center justify-center">
                        <Link2 className="h-3 w-3 text-purple-400" />
                      </div>
                    )}
                    
                    <div className="flex items-start justify-between">
                      <div className="flex-1">
                        <div className="flex items-center gap-2 mb-1">
                          <span className="text-xl">
                            {getTechIcon(project.language || project.tech_stack?.frontend?.framework)}
                          </span>
                          <h4 className="font-semibold text-white group-hover:text-purple-300 transition-colors">
                            {project.name}
                          </h4>
                        </div>
                        
                        {project.description && (
                          <p className="text-sm text-slate-400 line-clamp-1 mb-2">
                            {project.description}
                          </p>
                        )}
                        
                        <div className="flex items-center gap-3 text-xs text-slate-500">
                          <span className="flex items-center gap-1">
                            <Clock className="h-3 w-3" />
                            {getRelativeTime(project.created_at)}
                          </span>
                          {project.files?.length > 0 && (
                            <span className="flex items-center gap-1">
                              <FileCode className="h-3 w-3" />
                              {project.files.length} files
                            </span>
                          )}
                          {project.tags?.length > 0 && (
                            <div className="flex gap-1">
                              {project.tags.slice(0, 3).map(tag => (
                                <Badge key={tag} variant="secondary" className="text-[10px] px-1 py-0">
                                  {tag}
                                </Badge>
                              ))}
                            </div>
                          )}
                        </div>
                      </div>
                      
                      <ChevronRight className="h-5 w-5 text-slate-600 group-hover:text-purple-400 transition-colors" />
                    </div>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>
    );
  };

  // Render connections view
  const renderConnections = () => {
    const connectedProjects = projects.filter(p => p.connections?.length > 0);
    
    if (connectedProjects.length === 0) {
      return (
        <div className="text-center py-12">
          <GitBranch className="h-12 w-12 text-slate-600 mx-auto mb-4" />
          <h3 className="text-lg font-semibold text-white mb-2">No Connections Yet</h3>
          <p className="text-slate-400 text-sm max-w-md mx-auto">
            As you build more projects, the AI will identify and suggest connections
            between them based on shared tech, features, and patterns.
          </p>
        </div>
      );
    }

    return (
      <div className="grid grid-cols-2 gap-4">
        {connectedProjects.map(project => (
          <Card key={project.id} className="bg-slate-900/50 border-slate-700">
            <CardContent className="p-4">
              <div className="flex items-center gap-2 mb-3">
                <span className="text-xl">{getTechIcon(project.language)}</span>
                <h4 className="font-semibold text-white">{project.name}</h4>
              </div>
              
              <div className="space-y-2">
                <p className="text-xs text-slate-400">Connected to:</p>
                {project.connections.map((conn, idx) => {
                  const connectedProject = projects.find(p => p.id === conn.project_id);
                  return (
                    <div 
                      key={idx}
                      className="flex items-center gap-2 p-2 rounded bg-slate-800/50"
                    >
                      <div 
                        className="w-2 h-2 rounded-full"
                        style={{ backgroundColor: CONNECTION_COLORS[idx % CONNECTION_COLORS.length] }}
                      />
                      <span className="text-sm text-slate-300">
                        {connectedProject?.name || conn.project_id}
                      </span>
                      <Badge variant="outline" className="text-[10px] ml-auto">
                        {conn.type}
                      </Badge>
                    </div>
                  );
                })}
              </div>
            </CardContent>
          </Card>
        ))}
      </div>
    );
  };

  // Render grid view
  const renderGrid = () => (
    <div className="grid grid-cols-3 gap-4">
      {filteredProjects.map(project => (
        <Card 
          key={project.id}
          onClick={() => setSelectedProject(project)}
          className="bg-slate-900/50 border-slate-700 hover:border-purple-500/50 cursor-pointer transition-all group"
        >
          <CardContent className="p-4">
            <div className="flex items-center gap-2 mb-2">
              <span className="text-2xl">{getTechIcon(project.language)}</span>
              <div className="flex-1 min-w-0">
                <h4 className="font-semibold text-white truncate group-hover:text-purple-300">
                  {project.name}
                </h4>
                <p className="text-xs text-slate-500">{formatDate(project.created_at)}</p>
              </div>
            </div>
            
            {project.tags?.length > 0 && (
              <div className="flex flex-wrap gap-1 mt-2">
                {project.tags.slice(0, 4).map(tag => (
                  <Badge key={tag} variant="secondary" className="text-[10px]">
                    {tag}
                  </Badge>
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      ))}
    </div>
  );

  // Project detail modal
  const renderProjectDetail = () => {
    if (!selectedProject) return null;

    return (
      <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50" onClick={() => setSelectedProject(null)}>
        <div 
          className="bg-slate-900 border border-slate-700 rounded-xl max-w-lg w-full mx-4 p-6"
          onClick={e => e.stopPropagation()}
        >
          <div className="flex items-start justify-between mb-4">
            <div className="flex items-center gap-3">
              <span className="text-3xl">{getTechIcon(selectedProject.language)}</span>
              <div>
                <h3 className="text-xl font-bold text-white">{selectedProject.name}</h3>
                <p className="text-sm text-slate-400">{formatDate(selectedProject.created_at)}</p>
              </div>
            </div>
            <button onClick={() => setSelectedProject(null)} className="text-slate-400 hover:text-white">
              <X className="h-5 w-5" />
            </button>
          </div>

          {selectedProject.description && (
            <p className="text-slate-300 mb-4">{selectedProject.description}</p>
          )}

          {selectedProject.original_intent && (
            <div className="p-3 rounded-lg bg-purple-500/10 border border-purple-500/30 mb-4">
              <p className="text-xs text-purple-400 mb-1">Original Intent</p>
              <p className="text-sm text-slate-300">{selectedProject.original_intent}</p>
            </div>
          )}

          {selectedProject.tech_stack && Object.keys(selectedProject.tech_stack).length > 0 && (
            <div className="mb-4">
              <p className="text-xs text-slate-400 mb-2">Tech Stack</p>
              <div className="flex flex-wrap gap-2">
                {selectedProject.tech_stack.frontend?.framework && (
                  <Badge className="bg-blue-600">{selectedProject.tech_stack.frontend.framework}</Badge>
                )}
                {selectedProject.tech_stack.backend?.language && (
                  <Badge className="bg-green-600">{selectedProject.tech_stack.backend.language}</Badge>
                )}
              </div>
            </div>
          )}

          {selectedProject.connections?.length > 0 && (
            <div className="mb-4">
              <p className="text-xs text-slate-400 mb-2">Connected Projects</p>
              <div className="space-y-1">
                {selectedProject.connections.map((conn, idx) => (
                  <div key={idx} className="flex items-center gap-2 text-sm">
                    <Link2 className="h-3 w-3 text-purple-400" />
                    <span className="text-slate-300">{conn.project_id}</span>
                    <span className="text-slate-500">({conn.type})</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          <div className="flex gap-2 mt-6">
            <Button 
              className="flex-1 bg-purple-600 hover:bg-purple-700"
              onClick={() => {
                if (onProjectSelect) onProjectSelect(selectedProject);
                setSelectedProject(null);
                onClose();
              }}
            >
              <FolderOpen className="h-4 w-4 mr-2" />
              Open Project
            </Button>
          </div>
        </div>
      </div>
    );
  };

  return (
    <Dialog open={isOpen} onOpenChange={onClose}>
      <DialogContent className="max-w-4xl max-h-[90vh] bg-slate-950 border-slate-800 p-0 overflow-hidden">
        <DialogHeader className="px-6 py-4 border-b border-slate-800">
          <div className="flex items-center justify-between">
            <DialogTitle className="flex items-center gap-3 text-white">
              <div className="p-2 rounded-lg bg-gradient-to-br from-purple-600 via-pink-600 to-orange-500">
                <Layers className="h-5 w-5 text-white" />
              </div>
              <div>
                <span className="text-xl font-bold">Project Timeline</span>
                <p className="text-sm text-slate-400 font-normal">Your App Ecosystem</p>
              </div>
            </DialogTitle>
            
            <div className="flex items-center gap-2">
              <Tabs value={viewMode} onValueChange={setViewMode}>
                <TabsList className="bg-slate-800">
                  <TabsTrigger value="timeline" className="text-xs">Timeline</TabsTrigger>
                  <TabsTrigger value="grid" className="text-xs">Grid</TabsTrigger>
                  <TabsTrigger value="connections" className="text-xs">Connections</TabsTrigger>
                </TabsList>
              </Tabs>
            </div>
          </div>
        </DialogHeader>

        {/* Stats Bar */}
        <div className="px-6 py-3 border-b border-slate-800 bg-slate-900/50 flex items-center gap-6">
          <div className="flex items-center gap-2">
            <FolderOpen className="h-4 w-4 text-purple-400" />
            <span className="text-sm text-white font-medium">{projects.length}</span>
            <span className="text-xs text-slate-400">Projects</span>
          </div>
          <div className="flex items-center gap-2">
            <Link2 className="h-4 w-4 text-pink-400" />
            <span className="text-sm text-white font-medium">
              {projects.filter(p => p.connections?.length > 0).length}
            </span>
            <span className="text-xs text-slate-400">Connected</span>
          </div>
          <div className="flex-1" />
          <div className="flex gap-2">
            {['all', 'recent', 'connected'].map(f => (
              <Button
                key={f}
                size="sm"
                variant={filter === f ? 'default' : 'ghost'}
                onClick={() => setFilter(f)}
                className="text-xs h-7"
              >
                {f.charAt(0).toUpperCase() + f.slice(1)}
              </Button>
            ))}
          </div>
        </div>

        {/* Content */}
        <ScrollArea className="flex-1 h-[calc(90vh-180px)]">
          <div className="p-6">
            {loading ? (
              <div className="flex items-center justify-center py-12">
                <div className="w-8 h-8 border-2 border-purple-500 border-t-transparent rounded-full animate-spin" />
              </div>
            ) : projects.length === 0 ? (
              <div className="text-center py-12">
                <Sparkles className="h-12 w-12 text-slate-600 mx-auto mb-4" />
                <h3 className="text-lg font-semibold text-white mb-2">No Projects Yet</h3>
                <p className="text-slate-400 text-sm">
                  Start building with the autonomous agent to see your projects here!
                </p>
              </div>
            ) : (
              <>
                {viewMode === 'timeline' && renderTimeline()}
                {viewMode === 'grid' && renderGrid()}
                {viewMode === 'connections' && renderConnections()}
              </>
            )}
          </div>
        </ScrollArea>

        {/* Project Detail Modal */}
        {selectedProject && renderProjectDetail()}
      </DialogContent>
    </Dialog>
  );
};

export default ProjectTimeline;
