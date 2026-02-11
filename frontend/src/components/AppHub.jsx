import React, { useState, useEffect } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { hubAPI } from '../services/hubApi';
import { projectsAPI, filesAPI } from '../services/api';
import { Button } from './ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle, CardFooter } from './ui/card';
import { Badge } from './ui/badge';
import { Input } from './ui/input';
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from './ui/dialog';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './ui/tabs';
import { 
  Store, Search, ArrowLeft, Loader2, Star, Download, 
  CreditCard, Bitcoin, DollarSign, Check, X, Sparkles,
  Code, Music, Shield, Briefcase, Palette, Brain, Gamepad2, 
  GraduationCap, Users, ChevronRight, ExternalLink, Wand2,
  FolderOpen, LogOut, Bot, Rocket
} from 'lucide-react';
import { toast } from 'sonner';
import AdvancedAgentPanel from './AdvancedAgentPanel';

// Category icons mapping
const CATEGORY_ICONS = {
  'developer-tools': Code,
  'music': Music,
  'security': Shield,
  'productivity': Briefcase,
  'design': Palette,
  'ai': Brain,
  'games': Gamepad2,
  'finance': DollarSign,
  'education': GraduationCap,
  'social': Users
};

const AppHub = ({ user, onLogout }) => {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  
  const [apps, setApps] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedCategory, setSelectedCategory] = useState(null);
  const [selectedApp, setSelectedApp] = useState(null);
  const [purchasing, setPurchasing] = useState(false);
  const [paymentDialogOpen, setPaymentDialogOpen] = useState(false);
  const [selectedTier, setSelectedTier] = useState(null);
  const [myPurchases, setMyPurchases] = useState([]);
  const [showAgentPanel, setShowAgentPanel] = useState(false);
  
  // Check for payment success redirect
  useEffect(() => {
    const sessionId = searchParams.get('session_id');
    const provider = searchParams.get('provider');
    
    if (sessionId || provider === 'coinbase') {
      toast.success('Payment completed! Thank you for your purchase.');
      loadMyPurchases();
    }
  }, [searchParams]);
  
  useEffect(() => {
    loadData();
  }, []);
  
  const loadData = async () => {
    try {
      setLoading(true);
      const [appsRes, categoriesRes, purchasesRes] = await Promise.all([
        hubAPI.listApps(),
        hubAPI.getCategories(),
        hubAPI.getMyPurchases().catch(() => ({ purchases: [] }))
      ]);
      
      setApps(appsRes.apps || []);
      setCategories(categoriesRes.categories || []);
      setMyPurchases(purchasesRes.purchases || []);
    } catch (error) {
      console.error('Failed to load app hub data:', error);
      toast.error('Failed to load apps');
    } finally {
      setLoading(false);
    }
  };
  
  const loadMyPurchases = async () => {
    try {
      const res = await hubAPI.getMyPurchases();
      setMyPurchases(res.purchases || []);
    } catch (error) {
      console.error('Failed to load purchases:', error);
    }
  };
  
  const filteredApps = apps.filter(app => {
    const matchesSearch = !searchQuery || 
      app.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      app.description.toLowerCase().includes(searchQuery.toLowerCase());
    const matchesCategory = !selectedCategory || app.category === selectedCategory;
    return matchesSearch && matchesCategory;
  });
  
  const isPurchased = (appId) => {
    return myPurchases.some(p => p.app_id === appId);
  };
  
  const handlePurchase = async (app, tier, method) => {
    setPurchasing(true);
    const originUrl = window.location.origin;
    
    try {
      if (method === 'stripe') {
        const result = await hubAPI.createStripeCheckout(app.id, tier.id, originUrl);
        if (result.free) {
          toast.success('Free tier activated!');
          loadMyPurchases();
          setPaymentDialogOpen(false);
        } else if (result.checkout_url) {
          window.location.href = result.checkout_url;
        }
      } else if (method === 'paypal') {
        const result = await hubAPI.createPayPalOrder(app.id, tier.id, originUrl);
        if (result.approval_url) {
          // Redirect to PayPal for approval
          window.location.href = result.approval_url;
        } else {
          toast.error('Failed to create PayPal order');
        }
      } else if (method === 'coinbase') {
        const result = await hubAPI.createCoinbaseCharge(app.id, tier.id, originUrl);
        if (result.hosted_url) {
          window.open(result.hosted_url, '_blank');
          toast.info('Coinbase Commerce opened in new tab');
        }
      }
    } catch (error) {
      console.error('Payment error:', error);
      toast.error(error.response?.data?.detail || 'Payment failed');
    } finally {
      setPurchasing(false);
    }
  };
  
  const CategoryIcon = ({ category }) => {
    const Icon = CATEGORY_ICONS[category] || Code;
    return <Icon className="h-4 w-4" />;
  };
  
  // Check if user is admin
  const isAdmin = user?.is_admin || user?.role === 'admin';
  
  const formatPrice = (price, billingType) => {
    // Admin gets everything free
    if (isAdmin) return 'Admin, Free';
    if (price === 0) return 'Free';
    const suffix = billingType === 'monthly' ? '/mo' : billingType === 'yearly' ? '/yr' : '';
    return `$${price.toFixed(2)}${suffix}`;
  };
  
  // Admin has access to all apps
  const hasAccess = (appId) => {
    if (isAdmin) return true;
    return isPurchased(appId);
  };
  
  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-800 flex items-center justify-center">
        <Loader2 className="h-8 w-8 animate-spin text-purple-400" />
      </div>
    );
  }
  
  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-800">
      {/* Header */}
      <header className="border-b border-slate-700 bg-slate-900/80 backdrop-blur-sm sticky top-0 z-10">
        <div className="container mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <div className="flex items-center gap-3">
                <div className="p-2 bg-gradient-to-br from-purple-500 to-pink-500 rounded-lg">
                  <Store className="h-6 w-6 text-white" />
                </div>
                <div>
                  <h1 className="text-xl font-bold text-white">KSR Shiesty Vibes</h1>
                  <p className="text-xs text-slate-400">App Hub & AI Builder</p>
                </div>
              </div>
            </div>
            
            {/* Search */}
            <div className="flex-1 max-w-md mx-8">
              <div className="relative">
                <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-slate-400" />
                <Input
                  type="text"
                  placeholder="Search apps..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="pl-10 bg-slate-800 border-slate-700 text-white"
                  data-testid="app-search-input"
                />
              </div>
            </div>
            
            <div className="flex items-center gap-3">
              {/* Build with AI Button */}
              <Button
                onClick={() => setShowAgentPanel(true)}
                className="bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700"
                data-testid="build-with-ai-btn"
              >
                <Wand2 className="h-4 w-4 mr-2" />
                Build with AI
              </Button>
              
              {/* My Projects */}
              <Button
                variant="outline"
                onClick={() => navigate('/projects')}
                className="border-slate-600 text-slate-300 hover:bg-slate-800"
                data-testid="my-projects-btn"
              >
                <FolderOpen className="h-4 w-4 mr-2" />
                My Projects
              </Button>
              
              <Badge variant="outline" className="text-purple-400 border-purple-400">
                {myPurchases.length} Owned
              </Badge>
              
              {/* User Menu */}
              {user && (
                <div className="flex items-center gap-2 ml-2">
                  <span className="text-sm text-slate-400">{user.username}</span>
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={onLogout}
                    className="text-slate-400 hover:text-red-400"
                    data-testid="logout-btn"
                  >
                    <LogOut className="h-4 w-4" />
                  </Button>
                </div>
              )}
            </div>
          </div>
        </div>
      </header>
      
      <main className="container mx-auto px-6 py-8">
        <div className="flex gap-8">
          {/* Sidebar - Categories */}
          <aside className="w-64 flex-shrink-0">
            <div className="sticky top-24">
              <h3 className="text-sm font-semibold text-slate-400 uppercase mb-4">Categories</h3>
              <div className="space-y-1">
                <button
                  onClick={() => setSelectedCategory(null)}
                  className={`w-full flex items-center gap-3 px-3 py-2 rounded-lg transition-colors ${
                    !selectedCategory ? 'bg-purple-500/20 text-purple-300' : 'text-slate-400 hover:bg-slate-800'
                  }`}
                  data-testid="category-all"
                >
                  <Sparkles className="h-4 w-4" />
                  <span>All Apps</span>
                  <Badge variant="secondary" className="ml-auto text-xs">{apps.length}</Badge>
                </button>
                {categories.map((cat) => (
                  <button
                    key={cat.id}
                    onClick={() => setSelectedCategory(cat.id)}
                    className={`w-full flex items-center gap-3 px-3 py-2 rounded-lg transition-colors ${
                      selectedCategory === cat.id ? 'bg-purple-500/20 text-purple-300' : 'text-slate-400 hover:bg-slate-800'
                    }`}
                    data-testid={`category-${cat.id}`}
                  >
                    <CategoryIcon category={cat.id} />
                    <span>{cat.name}</span>
                  </button>
                ))}
              </div>
              
              {/* Payment Methods Info */}
              <div className="mt-8 p-4 bg-slate-800/50 rounded-lg border border-slate-700">
                <h4 className="text-sm font-semibold text-white mb-3">Accepted Payments</h4>
                <div className="space-y-2 text-xs text-slate-400">
                  <div className="flex items-center gap-2">
                    <CreditCard className="h-4 w-4 text-blue-400" />
                    <span>Credit/Debit (Stripe)</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <DollarSign className="h-4 w-4 text-yellow-400" />
                    <span>PayPal</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <Bitcoin className="h-4 w-4 text-orange-400" />
                    <span>Crypto (Coinbase)</span>
                  </div>
                </div>
              </div>
            </div>
          </aside>
          
          {/* Main Content - App Grid */}
          <div className="flex-1">
            {/* Featured Apps */}
            {!searchQuery && !selectedCategory && (
              <div className="mb-8">
                <h2 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
                  <Star className="h-5 w-5 text-yellow-400" />
                  Featured Apps
                </h2>
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
                  {apps.filter(a => a.is_featured).map((app) => (
                    <Card 
                      key={app.id}
                      className="bg-gradient-to-br from-purple-900/30 to-pink-900/30 border-purple-500/30 hover:border-purple-500/50 transition-all cursor-pointer"
                      onClick={() => setSelectedApp(app)}
                      data-testid={`featured-app-${app.slug}`}
                    >
                      <CardHeader className="pb-2">
                        <div className="flex items-start justify-between">
                          <div>
                            <CardTitle className="text-white flex items-center gap-2">
                              {app.name}
                              {hasAccess(app.id) && (
                                <Badge className="bg-green-500/20 text-green-400">
                                  {isAdmin ? '👑 Admin' : 'Owned'}
                                </Badge>
                              )}
                            </CardTitle>
                            <CardDescription className="text-slate-300">{app.short_description}</CardDescription>
                          </div>
                          <Badge variant="outline" className="text-yellow-400 border-yellow-400">
                            <Star className="h-3 w-3 mr-1 fill-current" />
                            Featured
                          </Badge>
                        </div>
                      </CardHeader>
                      <CardContent>
                        <div className="flex items-center gap-4 text-sm text-slate-400">
                          <span className="flex items-center gap-1">
                            <Download className="h-4 w-4" />
                            {app.downloads || 0}
                          </span>
                          <span className="flex items-center gap-1">
                            <CategoryIcon category={app.category} />
                            {categories.find(c => c.id === app.category)?.name || app.category}
                          </span>
                        </div>
                        <div className="mt-3 flex gap-2">
                          {app.price_tiers?.slice(0, 3).map((tier) => (
                            <Badge key={tier.id} variant="secondary" className="text-xs">
                              {tier.name}: {formatPrice(tier.price, tier.billing_type)}
                            </Badge>
                          ))}
                        </div>
                      </CardContent>
                    </Card>
                  ))}
                </div>
              </div>
            )}
            
            {/* All Apps */}
            <div>
              <h2 className="text-lg font-semibold text-white mb-4">
                {selectedCategory ? categories.find(c => c.id === selectedCategory)?.name : 'All Apps'}
                <span className="text-sm font-normal text-slate-400 ml-2">({filteredApps.length} apps)</span>
              </h2>
              
              {filteredApps.length === 0 ? (
                <div className="text-center py-12">
                  <Store className="h-12 w-12 text-slate-600 mx-auto mb-4" />
                  <p className="text-slate-400">No apps found</p>
                </div>
              ) : (
                <div 
                  className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 overflow-x-auto pb-4"
                  style={{ WebkitOverflowScrolling: 'touch' }}
                >
                  {filteredApps.map((app) => (
                    <Card 
                      key={app.id}
                      className="bg-slate-800/50 border-slate-700 hover:bg-slate-800 hover:border-slate-600 transition-all cursor-pointer group"
                      onClick={() => setSelectedApp(app)}
                      data-testid={`app-card-${app.slug}`}
                    >
                      <CardHeader className="pb-2">
                        <div className="flex items-start justify-between">
                          <CardTitle className="text-white text-base group-hover:text-purple-300 transition-colors">
                            {app.name}
                          </CardTitle>
                          {hasAccess(app.id) && (
                            <Badge className="bg-green-500/20 text-green-400 text-xs">
                              {isAdmin ? '👑 Admin' : 'Owned'}
                            </Badge>
                          )}
                        </div>
                        <CardDescription className="text-slate-400 text-sm line-clamp-2">
                          {app.short_description || app.description}
                        </CardDescription>
                      </CardHeader>
                      <CardContent className="pt-0">
                        <div className="flex items-center justify-between">
                          <div className="flex items-center gap-2 text-xs text-slate-500">
                            <CategoryIcon category={app.category} />
                            <span>{app.downloads || 0} downloads</span>
                          </div>
                          <div className="text-sm font-semibold text-purple-400">
                            {app.price_tiers?.[0] ? formatPrice(app.price_tiers[0].price, app.price_tiers[0].billing_type) : 'Free'}
                          </div>
                        </div>
                      </CardContent>
                    </Card>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      </main>
      
      {/* App Detail Dialog */}
      <Dialog open={!!selectedApp} onOpenChange={(open) => !open && setSelectedApp(null)}>
        <DialogContent className="bg-slate-900 border-slate-700 text-white max-w-2xl max-h-[90vh] overflow-y-auto">
          {selectedApp && (
            <>
              <DialogHeader>
                <div className="flex items-start justify-between">
                  <div>
                    <DialogTitle className="text-2xl flex items-center gap-3">
                      {selectedApp.name}
                      {hasAccess(selectedApp.id) && (
                        <Badge className="bg-green-500/20 text-green-400">
                          {isAdmin ? '👑 Admin Access' : 'Owned'}
                        </Badge>
                      )}
                    </DialogTitle>
                    <DialogDescription className="text-slate-400 mt-1">
                      {selectedApp.short_description}
                    </DialogDescription>
                  </div>
                  {selectedApp.is_featured && (
                    <Badge variant="outline" className="text-yellow-400 border-yellow-400">
                      <Star className="h-3 w-3 mr-1 fill-current" />
                      Featured
                    </Badge>
                  )}
                </div>
              </DialogHeader>
              
              {/* Description */}
              <div className="mt-4">
                <h4 className="font-semibold text-white mb-2">About</h4>
                <p className="text-slate-300 text-sm">{selectedApp.description}</p>
              </div>
              
              {/* Features */}
              {selectedApp.features?.length > 0 && (
                <div className="mt-4">
                  <h4 className="font-semibold text-white mb-2">Features</h4>
                  <ul className="grid grid-cols-2 gap-2">
                    {selectedApp.features.map((feature, idx) => (
                      <li key={idx} className="flex items-center gap-2 text-sm text-slate-300">
                        <Check className="h-4 w-4 text-green-400 flex-shrink-0" />
                        {feature}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
              
              {/* Pricing Tiers */}
              <div className="mt-6">
                <h4 className="font-semibold text-white mb-3">Pricing</h4>
                <div className="grid gap-3">
                  {selectedApp.price_tiers?.map((tier) => (
                    <div 
                      key={tier.id}
                      className={`p-4 rounded-lg border ${
                        hasAccess(selectedApp.id) 
                          ? 'bg-green-500/10 border-green-500/30' 
                          : 'bg-slate-800 border-slate-700 hover:border-purple-500/50'
                      } transition-colors`}
                    >
                      <div className="flex items-center justify-between">
                        <div>
                          <h5 className="font-semibold text-white">{tier.name}</h5>
                          <p className="text-2xl font-bold text-purple-400">
                            {formatPrice(tier.price, tier.billing_type)}
                          </p>
                        </div>
                        {hasAccess(selectedApp.id) ? (
                          <Button className="bg-green-600 hover:bg-green-700" disabled>
                            <Check className="h-4 w-4 mr-2" />
                            {isAdmin ? 'Admin Access' : 'Purchased'}
                          </Button>
                        ) : (
                          <Button 
                            className="bg-purple-600 hover:bg-purple-700"
                            onClick={(e) => {
                              e.stopPropagation();
                              setSelectedTier(tier);
                              setPaymentDialogOpen(true);
                            }}
                            data-testid={`buy-btn-${tier.id}`}
                          >
                            {tier.price === 0 ? 'Get Free' : 'Purchase'}
                            <ChevronRight className="h-4 w-4 ml-2" />
                          </Button>
                        )}
                      </div>
                      {tier.features?.length > 0 && (
                        <ul className="mt-3 space-y-1">
                          {tier.features.map((f, i) => (
                            <li key={i} className="flex items-center gap-2 text-sm text-slate-400">
                              <Check className="h-3 w-3 text-green-400" />
                              {f}
                            </li>
                          ))}
                        </ul>
                      )}
                    </div>
                  ))}
                </div>
              </div>
              
              {/* App URL */}
              {selectedApp.app_url && hasAccess(selectedApp.id) && (
                <div className="mt-4">
                  <Button 
                    className="w-full bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700"
                    onClick={() => window.open(selectedApp.app_url, '_blank')}
                  >
                    <ExternalLink className="h-4 w-4 mr-2" />
                    Launch App
                  </Button>
                </div>
              )}
            </>
          )}
        </DialogContent>
      </Dialog>
      
      {/* Payment Method Dialog */}
      <Dialog open={paymentDialogOpen} onOpenChange={setPaymentDialogOpen}>
        <DialogContent className="bg-slate-900 border-slate-700 text-white max-w-md">
          <DialogHeader>
            <DialogTitle>Choose Payment Method</DialogTitle>
            <DialogDescription className="text-slate-400">
              Purchase {selectedApp?.name} - {selectedTier?.name} ({formatPrice(selectedTier?.price || 0, selectedTier?.billing_type)})
            </DialogDescription>
          </DialogHeader>
          
          <div className="space-y-3 mt-4">
            {/* Free tier - auto purchase */}
            {selectedTier?.price === 0 ? (
              <Button
                className="w-full bg-green-600 hover:bg-green-700 h-14"
                onClick={() => handlePurchase(selectedApp, selectedTier, 'stripe')}
                disabled={purchasing}
                data-testid="free-purchase-btn"
              >
                {purchasing ? (
                  <Loader2 className="h-5 w-5 animate-spin mr-2" />
                ) : (
                  <Check className="h-5 w-5 mr-2" />
                )}
                Get Free Tier
              </Button>
            ) : (
              <>
                {/* Stripe */}
                <Button
                  className="w-full bg-gradient-to-r from-blue-600 to-blue-700 hover:from-blue-700 hover:to-blue-800 h-14 justify-start"
                  onClick={() => handlePurchase(selectedApp, selectedTier, 'stripe')}
                  disabled={purchasing}
                  data-testid="stripe-payment-btn"
                >
                  <CreditCard className="h-5 w-5 mr-3" />
                  <div className="text-left">
                    <div className="font-semibold">Credit / Debit Card</div>
                    <div className="text-xs text-blue-200">Powered by Stripe</div>
                  </div>
                </Button>
                
                {/* PayPal */}
                <Button
                  className="w-full bg-gradient-to-r from-yellow-500 to-yellow-600 hover:from-yellow-600 hover:to-yellow-700 h-14 justify-start text-slate-900"
                  onClick={() => handlePurchase(selectedApp, selectedTier, 'paypal')}
                  disabled={purchasing}
                  data-testid="paypal-payment-btn"
                >
                  <DollarSign className="h-5 w-5 mr-3" />
                  <div className="text-left">
                    <div className="font-semibold">PayPal</div>
                    <div className="text-xs text-yellow-800">Pay with PayPal balance</div>
                  </div>
                </Button>
                
                {/* Coinbase */}
                <Button
                  className="w-full bg-gradient-to-r from-orange-500 to-orange-600 hover:from-orange-600 hover:to-orange-700 h-14 justify-start"
                  onClick={() => handlePurchase(selectedApp, selectedTier, 'coinbase')}
                  disabled={purchasing}
                  data-testid="coinbase-payment-btn"
                >
                  <Bitcoin className="h-5 w-5 mr-3" />
                  <div className="text-left">
                    <div className="font-semibold">Cryptocurrency</div>
                    <div className="text-xs text-orange-200">BTC, ETH, USDC & more</div>
                  </div>
                </Button>
              </>
            )}
          </div>
          
          {purchasing && (
            <div className="flex items-center justify-center mt-4 text-purple-400">
              <Loader2 className="h-5 w-5 animate-spin mr-2" />
              Processing payment...
            </div>
          )}
        </DialogContent>
      </Dialog>
      
      {/* AI Agent Panel Dialog - Persistent, doesn't close on outside click */}
      <Dialog open={showAgentPanel} onOpenChange={(open) => {
        // Only allow closing via the X button, not by clicking outside
        if (!open) {
          // Save state to localStorage before "closing" (minimizing)
          const agentSession = JSON.parse(localStorage.getItem('agent_session') || '{}');
          agentSession.wasOpen = true;
          localStorage.setItem('agent_session', JSON.stringify(agentSession));
        }
        setShowAgentPanel(open);
      }}>
        <DialogContent 
          className="bg-slate-900 border-slate-700 text-white max-w-4xl h-[80vh] flex flex-col p-0"
          onPointerDownOutside={(e) => e.preventDefault()}
          onInteractOutside={(e) => e.preventDefault()}
        >
          <DialogHeader className="px-6 py-4 border-b border-slate-700">
            <DialogTitle className="flex items-center gap-2">
              <Bot className="h-5 w-5 text-purple-400" />
              AI Project Builder
            </DialogTitle>
            <DialogDescription className="text-slate-400">
              Describe what you want to build and let AI create it for you
            </DialogDescription>
          </DialogHeader>
          
          <div className="flex-1 overflow-hidden">
            <AdvancedAgentPanel
              projectId={null}
              currentCode=""
              persistSession={true}
              onProjectCreate={async (projectData) => {
                try {
                  toast.loading('Creating project...', { id: 'create-project' });
                  const newProject = await projectsAPI.create({
                    name: projectData.name || 'AI Generated Project',
                    language: projectData.language || 'javascript',
                    description: projectData.description || 'Created by AI Agent'
                  });
                  toast.success(`Project "${newProject.name}" created!`, { id: 'create-project' });
                  // Don't navigate yet - let agent finish creating files
                  return newProject;
                } catch (error) {
                  console.error('Failed to create project:', error);
                  toast.error('Failed to create project', { id: 'create-project' });
                  throw error;
                }
              }}
              onFileCreate={async (fileData) => {
                try {
                  // Get project ID from localStorage (set by agent panel)
                  const agentSession = JSON.parse(localStorage.getItem('agent_session') || '{}');
                  const targetProjectId = fileData.projectId || agentSession.projectId;
                  
                  if (!targetProjectId) {
                    console.error('No project ID for file creation');
                    return;
                  }
                  
                  await filesAPI.create(targetProjectId, {
                    name: fileData.name || fileData.path || 'untitled.js',
                    content: fileData.content || fileData.code || '',
                    type: 'file'
                  });
                  
                  toast.success(`Created: ${fileData.name || fileData.path}`, { duration: 1500 });
                } catch (error) {
                  console.error('File creation error:', error);
                  // Don't throw - let other files continue
                }
              }}
              onComplete={() => {
                // Navigate to editor when agent is done
                const agentSession = JSON.parse(localStorage.getItem('agent_session') || '{}');
                if (agentSession.projectId) {
                  setShowAgentPanel(false);
                  toast.success('🎉 Project ready! Opening editor...', { duration: 2000 });
                  setTimeout(() => {
                    navigate(`/editor/${agentSession.projectId}`);
                    localStorage.removeItem('agent_session');
                  }, 500);
                }
              }}
            />
          </div>
        </DialogContent>
      </Dialog>
    </div>
  );
};

export default AppHub;
