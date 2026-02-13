import React, { useState } from 'react';
import { 
  Upload, 
  Store, 
  Shield, 
  DollarSign, 
  Check, 
  X, 
  Loader2,
  AlertTriangle,
  FileCode,
  Tag
} from 'lucide-react';
import { Button } from './ui/button';
import { toast } from 'sonner';
import api from '../services/api';

const CATEGORIES = [
  { id: 'developer-tools', name: 'Developer Tools', icon: '🛠️' },
  { id: 'productivity', name: 'Productivity', icon: '📊' },
  { id: 'games', name: 'Games', icon: '🎮' },
  { id: 'education', name: 'Education', icon: '📚' },
  { id: 'utilities', name: 'Utilities', icon: '⚙️' },
  { id: 'entertainment', name: 'Entertainment', icon: '🎬' },
  { id: 'business', name: 'Business', icon: '💼' },
  { id: 'other', name: 'Other', icon: '📦' }
];

const AppSubmissionModal = ({ isOpen, onClose, project, onSuccess }) => {
  const [step, setStep] = useState(1); // 1: Details, 2: Scanning, 3: Result
  const [formData, setFormData] = useState({
    app_name: project?.name || '',
    description: '',
    price: 5,
    category: 'developer-tools'
  });
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [scanResult, setScanResult] = useState(null);
  const [submissionResult, setSubmissionResult] = useState(null);

  if (!isOpen) return null;

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: name === 'price' ? parseFloat(value) || 0 : value
    }));
  };

  const runSecurityScan = async () => {
    setStep(2);
    setIsSubmitting(true);
    
    try {
      const response = await api.post('/api/hub/scan-project', {
        project_id: project.id
      });
      
      setScanResult(response.data);
      
      if (response.data.passed) {
        // Auto-proceed to submission
        await submitApp();
      } else {
        setStep(3);
        setIsSubmitting(false);
      }
    } catch (error) {
      console.error('Scan error:', error);
      toast.error('Security scan failed');
      setScanResult({ passed: false, error: error.message });
      setStep(3);
      setIsSubmitting(false);
    }
  };

  const submitApp = async () => {
    try {
      const response = await api.post('/api/hub/submit-app', {
        project_id: project.id,
        app_name: formData.app_name,
        description: formData.description,
        price: formData.price,
        category: formData.category
      });
      
      setSubmissionResult(response.data);
      setStep(3);
      setIsSubmitting(false);
      
      if (response.data.status === 'pending_approval') {
        toast.success('App submitted for review!', {
          description: 'Admin will review and approve your app.'
        });
        if (onSuccess) onSuccess();
      }
    } catch (error) {
      console.error('Submission error:', error);
      toast.error(error.response?.data?.detail || 'Submission failed');
      setSubmissionResult({ success: false, error: error.message });
      setStep(3);
      setIsSubmitting(false);
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    
    // Validate
    if (!formData.app_name.trim()) {
      toast.error('App name is required');
      return;
    }
    if (formData.price < 1 || formData.price > 30) {
      toast.error('Price must be between $1 and $30');
      return;
    }
    
    runSecurityScan();
  };

  return (
    <div className="fixed inset-0 bg-black/70 flex items-center justify-center z-50 p-4">
      <div className="bg-slate-900 rounded-xl max-w-lg w-full max-h-[90vh] overflow-auto border border-slate-700">
        {/* Header */}
        <div className="p-4 border-b border-slate-700 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-lg bg-gradient-to-br from-purple-600 to-pink-600">
              <Store className="h-5 w-5 text-white" />
            </div>
            <div>
              <h2 className="font-semibold text-white">Submit to App Store</h2>
              <p className="text-xs text-slate-400">List your app on the marketplace</p>
            </div>
          </div>
          <Button variant="ghost" size="sm" onClick={onClose}>
            <X className="h-4 w-4" />
          </Button>
        </div>

        {/* Step Indicator */}
        <div className="px-4 pt-4">
          <div className="flex items-center gap-2 mb-4">
            {[1, 2, 3].map((s) => (
              <div key={s} className="flex items-center gap-2">
                <div className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium ${
                  step >= s 
                    ? 'bg-purple-600 text-white' 
                    : 'bg-slate-700 text-slate-400'
                }`}>
                  {step > s ? <Check className="h-4 w-4" /> : s}
                </div>
                {s < 3 && <div className={`w-12 h-0.5 ${step > s ? 'bg-purple-600' : 'bg-slate-700'}`} />}
              </div>
            ))}
          </div>
          <div className="flex justify-between text-xs text-slate-400 mb-4">
            <span>Details</span>
            <span>Security Scan</span>
            <span>Result</span>
          </div>
        </div>

        {/* Step 1: App Details */}
        {step === 1 && (
          <form onSubmit={handleSubmit} className="p-4 space-y-4">
            <div>
              <label className="block text-sm text-slate-300 mb-1">App Name</label>
              <input
                type="text"
                name="app_name"
                value={formData.app_name}
                onChange={handleInputChange}
                className="w-full px-3 py-2 bg-slate-800 border border-slate-700 rounded-lg text-white"
                placeholder="My Awesome App"
                required
              />
            </div>

            <div>
              <label className="block text-sm text-slate-300 mb-1">Description</label>
              <textarea
                name="description"
                value={formData.description}
                onChange={handleInputChange}
                className="w-full px-3 py-2 bg-slate-800 border border-slate-700 rounded-lg text-white h-24 resize-none"
                placeholder="Describe what your app does..."
              />
            </div>

            <div>
              <label className="block text-sm text-slate-300 mb-1">Category</label>
              <select
                name="category"
                value={formData.category}
                onChange={handleInputChange}
                className="w-full px-3 py-2 bg-slate-800 border border-slate-700 rounded-lg text-white"
              >
                {CATEGORIES.map(cat => (
                  <option key={cat.id} value={cat.id}>
                    {cat.icon} {cat.name}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-sm text-slate-300 mb-1">
                Monthly Price (${formData.price.toFixed(2)})
              </label>
              <input
                type="range"
                name="price"
                min="1"
                max="30"
                step="1"
                value={formData.price}
                onChange={handleInputChange}
                className="w-full"
              />
              <div className="flex justify-between text-xs text-slate-500 mt-1">
                <span>$1</span>
                <span>$15</span>
                <span>$30</span>
              </div>
            </div>

            {/* Pricing Info */}
            <div className="bg-slate-800/50 rounded-lg p-3 space-y-2 text-sm">
              <div className="flex justify-between text-slate-300">
                <span>Your price:</span>
                <span>${formData.price.toFixed(2)}/mo</span>
              </div>
              <div className="flex justify-between text-slate-400">
                <span>Platform fee (10%):</span>
                <span>-${(formData.price * 0.1).toFixed(2)}</span>
              </div>
              <div className="flex justify-between text-green-400 font-medium pt-2 border-t border-slate-700">
                <span>You receive:</span>
                <span>${(formData.price * 0.9).toFixed(2)}/mo per sale</span>
              </div>
            </div>

            <Button type="submit" className="w-full bg-purple-600 hover:bg-purple-700">
              <Shield className="h-4 w-4 mr-2" />
              Run Security Scan & Submit
            </Button>
          </form>
        )}

        {/* Step 2: Scanning */}
        {step === 2 && (
          <div className="p-8 text-center">
            <Loader2 className="h-12 w-12 text-purple-400 animate-spin mx-auto mb-4" />
            <h3 className="text-lg font-medium text-white mb-2">
              {isSubmitting ? 'Scanning for Security Issues...' : 'Submitting...'}
            </h3>
            <p className="text-sm text-slate-400">
              Checking for malware, vulnerabilities, and malicious code
            </p>
            
            <div className="mt-6 space-y-2 text-left max-w-xs mx-auto">
              {['Malware signatures', 'Code injection', 'XSS vulnerabilities', 'Suspicious patterns'].map((check, i) => (
                <div key={i} className="flex items-center gap-2 text-sm text-slate-300">
                  <Loader2 className="h-3 w-3 animate-spin text-purple-400" />
                  <span>Checking {check}...</span>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Step 3: Result */}
        {step === 3 && (
          <div className="p-6">
            {scanResult?.passed === false ? (
              <div className="text-center">
                <div className="w-16 h-16 rounded-full bg-red-500/20 flex items-center justify-center mx-auto mb-4">
                  <AlertTriangle className="h-8 w-8 text-red-400" />
                </div>
                <h3 className="text-lg font-medium text-white mb-2">Security Issues Found</h3>
                <p className="text-sm text-slate-400 mb-4">
                  Your app contains code that failed our security scan.
                </p>
                
                {scanResult.issues && scanResult.issues.length > 0 && (
                  <div className="bg-slate-800 rounded-lg p-3 text-left max-h-40 overflow-auto">
                    {scanResult.issues.slice(0, 5).map((issue, i) => (
                      <div key={i} className="text-sm text-red-400 py-1">
                        • {issue.message || issue}
                      </div>
                    ))}
                  </div>
                )}
                
                <Button onClick={onClose} className="mt-4">
                  Close & Fix Issues
                </Button>
              </div>
            ) : submissionResult?.status === 'pending_approval' ? (
              <div className="text-center">
                <div className="w-16 h-16 rounded-full bg-green-500/20 flex items-center justify-center mx-auto mb-4">
                  <Check className="h-8 w-8 text-green-400" />
                </div>
                <h3 className="text-lg font-medium text-white mb-2">Submitted Successfully!</h3>
                <p className="text-sm text-slate-400 mb-4">
                  Your app has passed security scanning and is now pending admin approval.
                </p>
                <p className="text-xs text-slate-500">
                  Submission ID: {submissionResult.submission_id}
                </p>
                
                <Button onClick={onClose} className="mt-4 bg-green-600 hover:bg-green-700">
                  Done
                </Button>
              </div>
            ) : (
              <div className="text-center">
                <div className="w-16 h-16 rounded-full bg-yellow-500/20 flex items-center justify-center mx-auto mb-4">
                  <AlertTriangle className="h-8 w-8 text-yellow-400" />
                </div>
                <h3 className="text-lg font-medium text-white mb-2">Submission Issue</h3>
                <p className="text-sm text-slate-400 mb-4">
                  {submissionResult?.error || 'Something went wrong. Please try again.'}
                </p>
                <Button onClick={() => setStep(1)}>
                  Try Again
                </Button>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

export default AppSubmissionModal;
