import React, { useState, useEffect, useRef, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { mockLanguages } from '../mock';
import { Button } from './ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './ui/card';
import { Plus, Code2, Clock, Search, Loader2, Gamepad2, Globe, FileCode, Sparkles, Brain, Settings, Store, Layers, Upload, Github, Trash2, FolderUp, AlertTriangle } from 'lucide-react';
import { Input } from './ui/input';
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle, DialogTrigger } from './ui/dialog';
import { AlertDialog, AlertDialogAction, AlertDialogCancel, AlertDialogContent, AlertDialogDescription, AlertDialogFooter, AlertDialogHeader, AlertDialogTitle, AlertDialogTrigger } from './ui/alert-dialog';
import { Label } from './ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './ui/select';
import { Textarea } from './ui/textarea';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './ui/tabs';
import { projectsAPI, filesAPI } from '../services/api';
import { createFromTemplate } from '../services/aiService';
import { toast } from 'sonner';
import TeamDedication from './TeamDedication';
import TeamBanner from './TeamBanner';
import CommandButton from './CommandButton';
import APIConnectionModal from './APIConnectionModal';
import GitHubIntegration from './GitHubIntegration';
import ProjectTimeline from './ProjectTimeline';

// Project Templates
const TEMPLATES = [
  {
    id: 'javascript',
    name: 'JavaScript',
    icon: '📜',
    description: 'Basic JavaScript project',
    color: 'from-yellow-500 to-amber-500'
  },
  {
    id: 'python',
    name: 'Python',
    icon: '🐍',
    description: 'Python starter project',
    color: 'from-blue-500 to-cyan-500'
  },
  {
    id: 'html',
    name: 'HTML/CSS/JS',
    icon: '🌐',
    description: 'Web page with styling',
    color: 'from-orange-500 to-red-500'
  },
  {
    id: 'react',
    name: 'React',
    icon: '⚛️',
    description: 'React component starter',
    color: 'from-cyan-500 to-blue-500'
  },
  {
    id: 'game',
    name: 'Game Canvas',
    icon: '🎮',
    description: 'HTML5 Canvas game',
    color: 'from-purple-500 to-pink-500'
  }
];

const Dashboard = () => {
  const [showTeam, setShowTeam] = useState(false);
  const navigate = useNavigate();
  const [projects, setProjects] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState('');
  const [isCreateOpen, setIsCreateOpen] = useState(false);
  const [creating, setCreating] = useState(false);
  const [showAPIModal, setShowAPIModal] = useState(false);
  const [showTimeline, setShowTimeline] = useState(false);
  const [newProject, setNewProject] = useState({
    name: '',
    language: 'javascript',
    description: ''
  });

  // Check if we should show API connection modal on first visit
  useEffect(() => {
    const hasSkipped = localStorage.getItem('api_setup_skipped');
    const hasConnected = localStorage.getItem('leviathan_token');
    const hasSeenModal = sessionStorage.getItem('api_modal_shown');
    
    // Show modal if user hasn't skipped, hasn't connected, and hasn't seen it this session
    if (!hasSkipped && !hasConnected && !hasSeenModal) {
      // Small delay to let the dashboard render first
      setTimeout(() => {
        setShowAPIModal(true);
        sessionStorage.setItem('api_modal_shown', 'true');
      }, 500);
    }
  }, []);

  useEffect(() => {
    loadProjects();
  }, []);

  const loadProjects = async () => {
    try {
      const fetchedProjects = await projectsAPI.getAll();
      setProjects(fetchedProjects);
    } catch (error) {
      console.error('Error loading projects:', error);
      toast.error('Failed to load projects');
    } finally {
      setLoading(false);
    }
  };

  // Delete project
  const handleDeleteProject = async (projectId, projectName) => {
    try {
      await projectsAPI.delete(projectId);
      toast.success(`"${projectName}" deleted`);
      loadProjects(); // Refresh the list
    } catch (error) {
      console.error('Error deleting project:', error);
      toast.error('Failed to delete project');
    }
  };

  // Upload project from device (zip file)
  const handleUploadFromDevice = async (event) => {
    const file = event.target.files?.[0];
    if (!file) return;
    
    if (!file.name.endsWith('.zip')) {
      toast.error('Please upload a .zip file');
      return;
    }
    
    setCreating(true);
    toast.loading('Uploading project...', { id: 'upload' });
    
    try {
      const formData = new FormData();
      formData.append('file', file);
      
      // Create project first
      const projectName = file.name.replace('.zip', '');
      const project = await projectsAPI.create({
        name: projectName,
        language: 'javascript',
        description: `Uploaded from ${file.name}`
      });
      
      // Upload the zip to extract files
      const response = await fetch(`${process.env.REACT_APP_BACKEND_URL}/api/projects/${project.id}/upload`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token')}`
        },
        body: formData
      });
      
      if (!response.ok) {
        throw new Error('Upload failed');
      }
      
      toast.success('Project uploaded!', { id: 'upload' });
      navigate(`/editor/${project.id}`);
    } catch (error) {
      console.error('Upload error:', error);
      toast.error('Failed to upload project', { id: 'upload' });
    } finally {
      setCreating(false);
    }
  };

  const filteredProjects = projects.filter(project =>
    project.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
    project.description?.toLowerCase().includes(searchQuery.toLowerCase())
  );

  const handleCreateProject = async () => {
    if (!newProject.name) {
      toast.error('Please enter a project name');
      return;
    }

    setCreating(true);
    try {
      const project = await projectsAPI.create(newProject);
      toast.success('Project created successfully!');
      setIsCreateOpen(false);
      setNewProject({ name: '', language: 'javascript', description: '' });
      // Navigate after state updates
      setTimeout(() => {
        navigate(`/editor/${project.id}`);
      }, 100);
    } catch (error) {
      console.error('Error creating project:', error);
      toast.error('Failed to create project');
      setCreating(false);
    }
  };

  const handleCreateFromTemplate = async (templateId) => {
    const template = TEMPLATES.find(t => t.id === templateId);
    if (!template) return;
    
    setCreating(true);
    try {
      const result = await createFromTemplate(
        templateId, 
        `${template.name} Project`,
        `Created from ${template.name} template`
      );
      if (result.success) {
        toast.success(`${template.name} project created!`);
        setIsCreateOpen(false);
        setTimeout(() => {
          navigate(`/editor/${result.project.id}`);
        }, 100);
      }
    } catch (error) {
      console.error('Error creating from template:', error);
      toast.error('Failed to create project from template');
    } finally {
      setCreating(false);
    }
  };

  const formatDate = (dateString) => {
    if (!dateString) return 'Unknown';
    try {
      const date = new Date(dateString);
      if (isNaN(date.getTime())) return 'Unknown';
      return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
    } catch (error) {
      return 'Unknown';
    }
  };

  // Banner image URL
  const bannerUrl = "https://customer-assets.emergentagent.com/job_shiesty-code/artifacts/w1j6xht1_file_00000000ca687230b5e2dbac21300dc9%20%281%29.png";

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-800">
      {/* Header with Banner */}
      <header className="border-b border-slate-700 bg-slate-900/50 backdrop-blur-sm sticky top-0 z-10">
        {/* Banner Section - Large and Prominent */}
        <div className="relative h-32 overflow-hidden">
          <img 
            src={bannerUrl} 
            alt="KSR Shiesty Vibes Banner" 
            className="w-full h-full object-cover opacity-70"
          />
          <div className="absolute inset-0 bg-gradient-to-r from-slate-900/60 via-transparent to-slate-900/60" />
          <div className="absolute inset-0 bg-gradient-to-t from-slate-900/80 via-transparent to-transparent" />
          <div className="absolute inset-0 flex items-center justify-center">
            <div className="flex items-center space-x-4">
              <Code2 className="h-12 w-12 text-amber-400 drop-shadow-[0_0_10px_rgba(251,191,36,0.5)]" />
              <h1 className="text-4xl font-bold bg-gradient-to-r from-purple-400 via-pink-400 to-amber-400 bg-clip-text text-transparent drop-shadow-[0_2px_10px_rgba(0,0,0,0.8)]">
                KSR SHIESTY VIBES IDE
              </h1>
            </div>
          </div>
        </div>
        
        {/* Navigation Bar */}
        <div className="container mx-auto px-6 py-3 flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <span className="text-sm text-slate-400">Your Elite AI Coding Environment</span>
          </div>
          <div className="flex items-center space-x-3">
            {/* Project Timeline Button */}
            <Button
              variant="ghost"
              size="sm"
              onClick={() => setShowTimeline(true)}
              className="text-orange-400 hover:text-orange-300 hover:bg-orange-500/10"
              data-testid="timeline-btn"
            >
              <Layers className="h-4 w-4 mr-2" />
              Timeline
            </Button>
            {/* App Hub Button */}
            <Button
              variant="ghost"
              size="sm"
              onClick={() => navigate('/hub')}
              className="text-purple-400 hover:text-purple-300 hover:bg-purple-500/10"
              data-testid="app-hub-btn"
            >
              <Store className="h-4 w-4 mr-2" />
              App Hub
            </Button>
            {/* GitHub Integration */}
            <GitHubIntegration 
              onProjectImported={(project) => {
                loadProjects();
                if (project?.id) {
                  navigate(`/editor/${project.id}`);
                }
              }}
            />
            {/* Upload from Device */}
            <input
              type="file"
              accept=".zip"
              onChange={handleUploadFromDevice}
              className="hidden"
              id="upload-project-input"
            />
            <Button
              variant="ghost"
              size="sm"
              onClick={() => document.getElementById('upload-project-input')?.click()}
              className="text-cyan-400 hover:text-cyan-300 hover:bg-cyan-500/10"
              data-testid="upload-device-btn"
            >
              <FolderUp className="h-4 w-4 mr-2" />
              Upload
            </Button>
            {/* API Connection Button */}
            <Button
              variant="ghost"
              size="sm"
              onClick={() => setShowAPIModal(true)}
              className={`text-slate-300 hover:text-white ${
                localStorage.getItem('leviathan_token') ? 'text-green-400' : ''
              }`}
            >
              <Brain className="h-4 w-4 mr-2" />
              {localStorage.getItem('leviathan_token') ? 'API Connected' : 'Connect API'}
            </Button>
            <Button
              variant="ghost"
              size="sm"
              onClick={() => {
                localStorage.removeItem('token');
                localStorage.removeItem('user');
                window.location.href = '/login';
              }}
              className="text-slate-300 hover:text-white"
            >
              Logout
            </Button>
          <Dialog open={isCreateOpen} onOpenChange={setIsCreateOpen}>
            <DialogTrigger asChild>
              <Button className="bg-blue-600 hover:bg-blue-700 text-white">
                <Plus className="h-4 w-4 mr-2" />
                Create Project
              </Button>
            </DialogTrigger>
            <DialogContent className="bg-slate-800 text-white border-slate-700 max-w-2xl">
              <DialogHeader>
                <DialogTitle>Create New Project</DialogTitle>
                <DialogDescription className="text-slate-400">
                  Start from a template, upload from device, or create a custom project
                </DialogDescription>
              </DialogHeader>
              
              <Tabs defaultValue="templates" className="mt-4">
                <TabsList className="grid w-full grid-cols-2 bg-slate-900">
                  <TabsTrigger value="templates" className="data-[state=active]:bg-purple-600">
                    <Sparkles className="h-4 w-4 mr-2" />
                    Quick Start Templates
                  </TabsTrigger>
                  <TabsTrigger value="custom" className="data-[state=active]:bg-purple-600">
                    <FileCode className="h-4 w-4 mr-2" />
                    Custom Project
                  </TabsTrigger>
                </TabsList>
                
                {/* Templates Tab */}
                <TabsContent value="templates" className="mt-4">
                  <div className="grid grid-cols-2 gap-3">
                    {TEMPLATES.map((template) => (
                      <button
                        key={template.id}
                        onClick={() => handleCreateFromTemplate(template.id)}
                        disabled={creating}
                        className={`p-4 rounded-lg border border-slate-700 hover:border-purple-500 bg-gradient-to-br ${template.color} bg-opacity-10 hover:bg-opacity-20 transition-all text-left`}
                      >
                        <div className="flex items-center gap-3">
                          <span className="text-2xl">{template.icon}</span>
                          <div>
                            <h3 className="font-semibold text-white">{template.name}</h3>
                            <p className="text-xs text-slate-400">{template.description}</p>
                          </div>
                        </div>
                      </button>
                    ))}
                  </div>
                  {creating && (
                    <div className="flex items-center justify-center mt-4 text-purple-400">
                      <Loader2 className="h-5 w-5 animate-spin mr-2" />
                      Creating project...
                    </div>
                  )}
                </TabsContent>
                
                {/* Custom Tab */}
                <TabsContent value="custom" className="mt-4">
              <div className="space-y-4">
                <div>
                  <Label htmlFor="projectName">Project Name</Label>
                  <Input
                    id="projectName"
                    placeholder="My Awesome Project"
                    value={newProject.name}
                    onChange={(e) => setNewProject({ ...newProject, name: e.target.value })}
                    className="bg-slate-900 border-slate-700 text-white mt-2"
                  />
                </div>
                <div>
                  <Label htmlFor="language">Language</Label>
                  <Select
                    value={newProject.language}
                    onValueChange={(value) => setNewProject({ ...newProject, language: value })}
                  >
                    <SelectTrigger className="bg-slate-900 border-slate-700 text-white mt-2">
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent className="bg-slate-800 border-slate-700 max-h-[400px]">
                      {/* Group by category */}
                      {['Web', 'AI/Data', 'Systems', 'Enterprise', 'Mobile', 'Server', 'Scripting', 'Database'].map(category => {
                        const categoryLangs = mockLanguages.filter(lang => lang.category === category);
                        if (categoryLangs.length === 0) return null;
                        return (
                          <div key={category}>
                            <div className="px-2 py-1 text-xs font-semibold text-slate-500 uppercase">{category}</div>
                            {categoryLangs.map(lang => (
                              <SelectItem key={lang.id} value={lang.id} className="text-white hover:bg-slate-700">
                                {lang.icon} {lang.name}
                              </SelectItem>
                            ))}
                          </div>
                        );
                      })}
                    </SelectContent>
                  </Select>
                </div>
                <div>
                  <Label htmlFor="description">Description (optional)</Label>
                  <Textarea
                    id="description"
                    placeholder="Describe your project..."
                    value={newProject.description}
                    onChange={(e) => setNewProject({ ...newProject, description: e.target.value })}
                    className="bg-slate-900 border-slate-700 text-white mt-2 resize-none"
                    rows={3}
                  />
                </div>
                <Button
                  onClick={handleCreateProject}
                  disabled={!newProject.name || creating}
                  className="w-full bg-blue-600 hover:bg-blue-700 text-white"
                >
                  {creating ? (
                    <>
                      <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                      Creating...
                    </>
                  ) : (
                    'Create Project'
                  )}
                </Button>
              </div>
                </TabsContent>
              </Tabs>
            </DialogContent>
          </Dialog>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="container mx-auto px-6 py-8">
        {/* Team Banner */}
        <div className="mb-6">
          <TeamBanner onClick={() => setShowTeam(true)} />
        </div>

        {/* Search Bar */}
        <div className="mb-8">
          <div className="relative max-w-xl">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-5 w-5 text-slate-400" />
            <Input
              type="text"
              placeholder="Search projects..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="pl-10 bg-slate-900/50 border-slate-700 text-white placeholder:text-slate-500"
            />
          </div>
        </div>

        {/* Projects Grid */}
        <div>
          <h2 className="text-xl font-semibold text-white mb-4">My Projects</h2>
          {loading ? (
            <div className="flex items-center justify-center py-12">
              <Loader2 className="h-8 w-8 animate-spin text-blue-400" />
              <span className="ml-3 text-slate-400">Loading projects...</span>
            </div>
          ) : filteredProjects.length === 0 ? (
            <div className="text-center py-12">
              <p className="text-slate-400">
                {searchQuery ? 'No projects found matching your search.' : 'No projects yet. Create your first project!'}
              </p>
            </div>
          ) : (
            <div 
              className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 overflow-x-auto pb-4"
              style={{ WebkitOverflowScrolling: 'touch' }}
            >
              {filteredProjects.map(project => (
                <Card
                  key={project.id}
                  data-testid={`project-card-${project.id}`}
                  className="bg-slate-800/50 border-slate-700 hover:bg-slate-800/70 transition-all duration-200 cursor-pointer group backdrop-blur-sm relative"
                  onClick={() => navigate(`/editor/${project.id}`)}
                >
                  {/* Delete Button */}
                  <AlertDialog>
                    <AlertDialogTrigger asChild>
                      <Button
                        variant="ghost"
                        size="icon"
                        className="absolute top-2 right-2 opacity-0 group-hover:opacity-100 transition-opacity text-slate-500 hover:text-red-400 hover:bg-red-500/10 z-10"
                        onClick={(e) => e.stopPropagation()}
                        data-testid={`delete-project-${project.id}`}
                      >
                        <Trash2 className="h-4 w-4" />
                      </Button>
                    </AlertDialogTrigger>
                    <AlertDialogContent className="bg-slate-900 border-slate-700">
                      <AlertDialogHeader>
                        <AlertDialogTitle className="text-white flex items-center gap-2">
                          <AlertTriangle className="h-5 w-5 text-red-400" />
                          Delete Project?
                        </AlertDialogTitle>
                        <AlertDialogDescription className="text-slate-400">
                          Are you sure you want to delete <strong className="text-white">"{project.name}"</strong>? 
                          This action cannot be undone and all files will be permanently removed.
                        </AlertDialogDescription>
                      </AlertDialogHeader>
                      <AlertDialogFooter>
                        <AlertDialogCancel className="bg-slate-800 text-white border-slate-700 hover:bg-slate-700">
                          Cancel
                        </AlertDialogCancel>
                        <AlertDialogAction
                          onClick={(e) => {
                            e.stopPropagation();
                            handleDeleteProject(project.id, project.name);
                          }}
                          className="bg-red-600 hover:bg-red-700 text-white"
                        >
                          Delete
                        </AlertDialogAction>
                      </AlertDialogFooter>
                    </AlertDialogContent>
                  </AlertDialog>
                  
                  <CardHeader>
                    <div className="flex items-start justify-between">
                      <div className="flex-1">
                        <CardTitle className="text-white text-lg group-hover:text-blue-400 transition-colors">
                          {project.name}
                        </CardTitle>
                        <CardDescription className="text-slate-400 mt-1">
                          {mockLanguages.find(l => l.id === project.language)?.name || project.language}
                        </CardDescription>
                      </div>
                      <span className="text-2xl">
                        {mockLanguages.find(l => l.id === project.language)?.icon || '📄'}
                      </span>
                    </div>
                  </CardHeader>
                  <CardContent>
                    <p className="text-slate-400 text-sm mb-3 line-clamp-2">
                      {project.description || 'No description provided'}
                    </p>
                    <div className="flex items-center text-xs text-slate-500">
                      <Clock className="h-3 w-3 mr-1" />
                      Updated {formatDate(project.updated_at || project.updatedAt)}
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          )}
        </div>
      </main>

      {/* Team Dedication Modal */}
      <TeamDedication />
      
      {/* Command Button */}
      <CommandButton />

      {/* API Connection Modal - Shows after login */}
      <APIConnectionModal
        isOpen={showAPIModal}
        onClose={() => setShowAPIModal(false)}
        onSkip={() => setShowAPIModal(false)}
      />

      {/* Project Timeline Modal */}
      <ProjectTimeline
        isOpen={showTimeline}
        onClose={() => setShowTimeline(false)}
        onProjectSelect={(project) => {
          navigate(`/editor/${project.id}`);
        }}
      />
    </div>
  );
};

export default Dashboard;