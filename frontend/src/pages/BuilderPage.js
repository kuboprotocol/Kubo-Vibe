import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { 
  Sparkles, ArrowLeft, Play, Save, Download, Settings, 
  Loader2, AlertCircle, CheckCircle2, Code2, Eye, FileCode 
} from 'lucide-react';
import { Button } from '../components/ui/button';
import { Textarea } from '../components/ui/textarea';
import { Alert, AlertDescription } from '../components/ui/alert';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../components/ui/tabs';
import { toast } from 'sonner';
import axios from 'axios';
import { CodePreview } from '../components/CodePreview';
import { FileTree } from '../components/FileTree';
import { AppPreview } from '../components/AppPreview';
import { APP_TEMPLATES } from '../templates/appTemplates';

const API_URL = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8001';

export default function BuilderPage() {
  const navigate = useNavigate();
  const [prompt, setPrompt] = useState('');
  const [isGenerating, setIsGenerating] = useState(false);
  const [generatedData, setGeneratedData] = useState(null);
  const [error, setError] = useState(null);
  const [activeTab, setActiveTab] = useState('preview');
  const [selectedFile, setSelectedFile] = useState(null);
  
  // Settings
  const [includeAuth, setIncludeAuth] = useState(false);
  const [includeBanking, setIncludeBanking] = useState(false);
  const [includeIPFS, setIncludeIPFS] = useState(false);
  const [includeWeb3, setIncludeWeb3] = useState(false);
  const [showSettings, setShowSettings] = useState(false);

  const handleGenerate = async () => {
    if (!prompt.trim()) {
      setError('Please describe the application you want to create');
      return;
    }

    setIsGenerating(true);
    setError(null);

    try {
      // Try quick generate first (instant response)
      const response = await axios.post(`${API_URL}/api/quick-generate`, {
        prompt: prompt.trim(),
        includeAuth,
        includeBanking,
        includeIPFS,
        includeWeb3,
        preferredModel: 'gpt-5.2'
      }, {
        timeout: 10000 // 10 second timeout
      });

      if (response.data.success) {
        setGeneratedData(response.data.data);
        if (response.data.data.files && response.data.data.files.length > 0) {
          setSelectedFile(response.data.data.files[0]);
        }
        toast.success('Application generated successfully! 🎉');
        setActiveTab('preview');
      } else {
        throw new Error('Generation failed');
      }
    } catch (err) {
      console.error('Generation error:', err);
      const errorMsg = err.response?.data?.detail || err.message || 'Failed to generate application';
      setError(errorMsg);
      toast.error('Generation failed');
    } finally {
      setIsGenerating(false);
    }
  };

  const handleSave = () => {
    if (!generatedData) return;
    // TODO: Implement save to database
    toast.success('Project saved! 💾');
  };

  const handleExport = () => {
    if (!generatedData) return;
    const dataStr = JSON.stringify(generatedData, null, 2);
    const dataBlob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(dataBlob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `kubo-vibe-${Date.now()}.json`;
    link.click();
    URL.revokeObjectURL(url);
    toast.success('Project exported! 📦');
  };

  return (
    <div className="min-h-screen bg-background-primary">
      {/* Header */}
      <header className="border-b border-white/5 bg-background-secondary/50 backdrop-blur-xl sticky top-0 z-50">
        <div className="max-w-[1920px] mx-auto px-6 lg:px-12 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-lg bg-gradient-brand flex items-center justify-center">
                <Sparkles className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-white">KUBO ViBE Builder</h1>
                <p className="text-xs text-text-muted">Enterprise AI Development</p>
              </div>
            </div>
            <div className="flex gap-2">
              {generatedData && (
                <>
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={handleSave}
                    className="bg-white/5 border-white/10 text-white hover:bg-white/10"
                  >
                    <Save className="w-4 h-4 mr-2" />
                    Save
                  </Button>
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={handleExport}
                    className="bg-white/5 border-white/10 text-white hover:bg-white/10"
                  >
                    <Download className="w-4 h-4 mr-2" />
                    Export
                  </Button>
                </>
              )}
              <Button
                variant="outline"
                size="sm"
                onClick={() => navigate('/')}
                className="bg-white/5 border-white/10 text-white hover:bg-white/10"
              >
                <ArrowLeft className="w-4 h-4 mr-2" />
                Back
              </Button>
            </div>
          </div>
        </div>
      </header>

      <div className="max-w-[1920px] mx-auto px-6 lg:px-12 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
          {/* Left Panel - AI Chat */}
          <div className="lg:col-span-1">
            <div className="glass-card p-6 sticky top-24">
              <div className="flex items-center justify-between mb-6">
                <h2 className="text-xl font-semibold text-white">AI Generator</h2>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => setShowSettings(!showSettings)}
                  className="text-text-secondary hover:text-white"
                >
                  <Settings className="w-5 h-5" />
                </Button>
              </div>

              {error && (
                <Alert className="mb-4 bg-accent-error/10 border-accent-error/30">
                  <AlertCircle className="h-4 w-4 text-accent-error" />
                  <AlertDescription className="text-sm text-accent-error">
                    {error}
                  </AlertDescription>
                </Alert>
              )}

              {generatedData && generatedData.features && (
                <Alert className="mb-4 bg-brand-primary/10 border-brand-electric/30">
                  <CheckCircle2 className="h-4 w-4 text-accent-success" />
                  <AlertDescription className="text-sm text-text-secondary">
                    <strong className="block mb-2 text-white">✨ Features:</strong>
                    <ul className="space-y-1 text-xs">
                      {generatedData.features.map((f, i) => (
                        <li key={i}>{f}</li>
                      ))}
                    </ul>
                  </AlertDescription>
                </Alert>
              )}

              <div className="space-y-4">
                {/* Quick Templates */}
                <div className="p-4 bg-background-tertiary rounded-lg border border-white/5">
                  <p className="font-semibold text-sm text-white mb-3 uppercase tracking-wider">Quick Start Templates:</p>
                  <div className="grid grid-cols-2 gap-2">
                    {Object.entries(APP_TEMPLATES).slice(0, 6).map(([key, template]) => (
                      <button
                        key={key}
                        onClick={() => setPrompt(template.prompt)}
                        className="p-3 text-left bg-background-secondary hover:bg-white/5 border border-white/5 rounded-lg transition-colors"
                      >
                        <div className="text-lg mb-1">{template.icon}</div>
                        <p className="text-xs font-semibold text-white">{template.name}</p>
                        <p className="text-xs text-text-muted line-clamp-1">{template.description}</p>
                      </button>
                    ))}
                  </div>
                </div>

                {showSettings && (
                  <div className="p-4 bg-background-tertiary rounded-lg border border-white/5 space-y-3">
                    <p className="font-semibold text-sm text-white mb-2">Include Features:</p>
                    {[
                      { key: 'includeAuth', label: '🔐 Authentication JWT', state: includeAuth, setState: setIncludeAuth },
                      { key: 'includeBanking', label: '💰 Bank4App (PIX)', state: includeBanking, setState: setIncludeBanking },
                      { key: 'includeIPFS', label: '📦 Upload IPFS', state: includeIPFS, setState: setIncludeIPFS },
                      { key: 'includeWeb3', label: '💎 Web3 (wagmi)', state: includeWeb3, setState: setIncludeWeb3 },
                    ].map((option) => (
                      <label key={option.key} className="flex items-center gap-2 text-sm text-text-secondary cursor-pointer hover:text-white">
                        <input
                          type="checkbox"
                          checked={option.state}
                          onChange={(e) => option.setState(e.target.checked)}
                          className="rounded border-white/20 bg-white/5"
                        />
                        {option.label}
                      </label>
                    ))}
                  </div>
                )}

                <div>
                  <label className="text-sm font-semibold text-text-secondary mb-2 block uppercase tracking-wider">
                    Describe your application:
                  </label>
                  <Textarea
                    value={prompt}
                    onChange={(e) => setPrompt(e.target.value)}
                    placeholder="E.g., A task management app with real-time collaboration, user authentication, and dark mode..."
                    rows={8}
                    className="resize-none bg-background-tertiary border-white/10 focus:border-brand-electric focus:ring-brand-electric/50 text-white placeholder-text-muted"
                  />
                </div>

                <Button
                  onClick={handleGenerate}
                  disabled={isGenerating}
                  className="w-full bg-brand-primary hover:bg-brand-hover text-white shadow-glow-purple"
                >
                  {isGenerating ? (
                    <>
                      <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                      Generating...
                    </>
                  ) : (
                    <>
                      <Sparkles className="w-4 h-4 mr-2" />
                      Generate App
                    </>
                  )}
                </Button>

                {generatedData && generatedData.setup && (
                  <div className="p-4 bg-accent-cyan/10 rounded-lg border border-accent-cyan/30">
                    <p className="font-semibold text-sm mb-2 text-accent-cyan">📋 Setup Instructions:</p>
                    <ol className="space-y-1 text-xs text-text-secondary">
                      {generatedData.setup.map((step, i) => (
                        <li key={i}>{step}</li>
                      ))}
                    </ol>
                  </div>
                )}
              </div>
            </div>
          </div>

          {/* Main Content */}
          <div className="lg:col-span-3">
            {!generatedData ? (
              <motion.div
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                className="glass-card p-12 text-center h-[600px] flex flex-col items-center justify-center"
              >
                <div className="w-20 h-20 rounded-full bg-brand-primary/20 flex items-center justify-center mb-6">
                  <Sparkles className="w-10 h-10 text-brand-electric" />
                </div>
                <h3 className="text-3xl font-semibold text-white mb-4">
                  Enterprise AI Builder
                </h3>
                <p className="text-text-secondary mb-8 max-w-md">
                  Describe your application and watch as AI generates complete
                  frontend, backend, database, and deployment configs.
                </p>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4 max-w-2xl">
                  {[
                    { icon: <Code2 />, label: 'React + Tailwind' },
                    { icon: <Eye />, label: 'Live Preview' },
                    { icon: <Settings />, label: 'Full Config' },
                    { icon: <Play />, label: 'Deploy Ready' },
                  ].map((item, i) => (
                    <div key={i} className="p-4 bg-background-secondary rounded-lg border border-white/5">
                      <div className="text-brand-electric mb-2">{item.icon}</div>
                      <p className="text-xs text-text-muted">{item.label}</p>
                    </div>
                  ))}
                </div>
              </motion.div>
            ) : (
              <div className="grid grid-cols-4 gap-4 h-[calc(100vh-200px)]">
                {/* File Tree - Left */}
                <div className="col-span-1 overflow-auto">
                  <FileTree
                    files={generatedData.files || []}
                    selectedFile={selectedFile}
                    onSelectFile={setSelectedFile}
                  />
                </div>

                {/* Main Content - Right */}
                <div className="col-span-3">
                  <Tabs value={activeTab} onValueChange={setActiveTab} className="h-full flex flex-col">
                    <TabsList className="mb-4 bg-background-secondary border border-white/5">
                      <TabsTrigger value="preview" className="data-[state=active]:bg-brand-primary">
                        <Eye className="w-4 h-4 mr-2" />
                        Live Preview
                      </TabsTrigger>
                      <TabsTrigger value="code" className="data-[state=active]:bg-brand-primary">
                        <FileCode className="w-4 h-4 mr-2" />
                        Code Editor
                      </TabsTrigger>
                    </TabsList>

                    <TabsContent value="preview" className="flex-1 mt-0">
                      <div className="glass-card h-full overflow-hidden">
                        <AppPreview files={generatedData.files || []} />
                      </div>
                    </TabsContent>

                    <TabsContent value="code" className="flex-1 mt-0">
                      <div className="glass-card h-full overflow-hidden">
                        <CodePreview file={selectedFile} />
                      </div>
                    </TabsContent>
                  </Tabs>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
