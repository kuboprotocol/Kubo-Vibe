import React from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Sparkles, Zap, Code2, Rocket, Database, Shield, Cloud } from 'lucide-react';
import { Button } from '../components/ui/button';

export default function HomePage() {
  const navigate = useNavigate();

  const features = [
    {
      icon: <Code2 className="w-8 h-8" />,
      title: 'AI Code Generation',
      description: 'Generate complete applications with GPT-5.2, Claude Sonnet, and more',
      gradient: 'from-violet-500 to-purple-600'
    },
    {
      icon: <Zap className="w-8 h-8" />,
      title: 'Real-time Preview',
      description: 'See your app come to life instantly with live preview and hot reload',
      gradient: 'from-cyan-500 to-blue-600'
    },
    {
      icon: <Database className="w-8 h-8" />,
      title: 'Full-Stack Ready',
      description: 'Frontend, backend, database, and authentication - all generated',
      gradient: 'from-emerald-500 to-green-600'
    },
    {
      icon: <Shield className="w-8 h-8" />,
      title: 'Enterprise Security',
      description: 'Built-in authentication, encryption, and security best practices',
      gradient: 'from-orange-500 to-red-600'
    },
    {
      icon: <Cloud className="w-8 h-8" />,
      title: 'One-Click Deploy',
      description: 'Deploy to production with IPFS, edge networks, and custom domains',
      gradient: 'from-pink-500 to-rose-600'
    },
    {
      icon: <Rocket className="w-8 h-8" />,
      title: 'Web3 & Banking',
      description: 'Blockchain integration, NFTs, and PIX payment system included',
      gradient: 'from-indigo-500 to-purple-600'
    }
  ];

  return (
    <div className="min-h-screen bg-background-primary relative overflow-hidden">
      {/* Noise texture */}
      <div className="noise-bg absolute inset-0" />
      
      {/* Gradient orbs */}
      <div className="absolute top-0 left-1/4 w-96 h-96 bg-brand-primary/20 rounded-full blur-3xl" />
      <div className="absolute bottom-0 right-1/4 w-96 h-96 bg-accent-creative/20 rounded-full blur-3xl" />

      {/* Header */}
      <header className="relative z-10 border-b border-white/5 bg-background-primary/50 backdrop-blur-xl">
        <div className="max-w-7xl mx-auto px-6 lg:px-12 py-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-lg bg-gradient-brand flex items-center justify-center">
                <Sparkles className="w-6 h-6 text-white" />
              </div>
              <h1 className="text-2xl font-bold text-white">KUBO ViBE</h1>
              <span className="px-2 py-1 text-xs font-mono bg-brand-primary/20 text-brand-electric border border-brand-electric/30 rounded">v2.0</span>
            </div>
            <div className="flex gap-4">
              <Button
                variant="ghost"
                onClick={() => navigate('/dashboard')}
                className="text-text-secondary hover:text-white"
              >
                Dashboard
              </Button>
              <Button
                onClick={() => navigate('/builder')}
                className="bg-brand-primary hover:bg-brand-hover text-white shadow-glow-purple"
              >
                Start Building
              </Button>
            </div>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="relative z-10 px-6 lg:px-12 py-24 md:py-32">
        <div className="max-w-7xl mx-auto">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
            className="text-center max-w-4xl mx-auto"
          >
            <div className="inline-flex items-center gap-2 px-4 py-2 bg-brand-primary/10 border border-brand-electric/30 rounded-full mb-8">
              <Sparkles className="w-4 h-4 text-brand-electric" />
              <span className="text-sm font-medium text-text-secondary">Powered by Enterprise AI</span>
            </div>
            
            <h1 className="text-5xl md:text-7xl font-semibold tracking-tight text-white mb-6">
              Build Production Apps
              <br />
              <span className="text-gradient">in Minutes, Not Months</span>
            </h1>
            
            <p className="text-lg md:text-xl leading-relaxed text-text-secondary mb-12 max-w-2xl mx-auto">
              The most powerful AI development platform. Generate complete full-stack applications
              with AI, deploy instantly, and scale globally.
            </p>
            
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Button
                size="lg"
                onClick={() => navigate('/builder')}
                className="bg-brand-primary hover:bg-brand-hover text-white shadow-glow-purple px-8 py-6 text-lg"
              >
                <Rocket className="w-5 h-5 mr-2" />
                Start Building Free
              </Button>
              <Button
                size="lg"
                variant="outline"
                className="bg-white/5 hover:bg-white/10 border-white/10 text-white px-8 py-6 text-lg"
                onClick={() => document.getElementById('features')?.scrollIntoView({ behavior: 'smooth' })}
              >
                See Features
              </Button>
            </div>

            {/* Stats */}
            <div className="grid grid-cols-3 gap-8 mt-16 max-w-2xl mx-auto">
              <div>
                <p className="text-3xl font-bold text-white mb-1">10K+</p>
                <p className="text-sm text-text-muted">Apps Generated</p>
              </div>
              <div>
                <p className="text-3xl font-bold text-white mb-1">99.9%</p>
                <p className="text-sm text-text-muted">Uptime</p>
              </div>
              <div>
                <p className="text-3xl font-bold text-white mb-1">&lt;2min</p>
                <p className="text-sm text-text-muted">Avg Deploy Time</p>
              </div>
            </div>
          </motion.div>
        </div>
      </section>

      {/* Features Section */}
      <section id="features" className="relative z-10 px-6 lg:px-12 py-24">
        <div className="max-w-7xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-3xl md:text-5xl font-medium tracking-tight text-white mb-4">
              Everything You Need
            </h2>
            <p className="text-xl text-text-secondary">
              Professional-grade tools for modern development
            </p>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
            {features.map((feature, index) => (
              <motion.div
                key={index}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.5, delay: index * 0.1 }}
                viewport={{ once: true }}
                className="glass-card p-6 hover:border-brand-electric/30 transition-all duration-300 group"
              >
                <div className={`w-14 h-14 rounded-lg bg-gradient-to-br ${feature.gradient} flex items-center justify-center mb-4 group-hover:scale-110 transition-transform`}>
                  {feature.icon}
                </div>
                <h3 className="text-xl font-medium text-white mb-2">{feature.title}</h3>
                <p className="text-sm text-text-secondary leading-relaxed">{feature.description}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="relative z-10 px-6 lg:px-12 py-24">
        <div className="max-w-4xl mx-auto">
          <div className="glass-card p-12 text-center relative overflow-hidden">
            <div className="absolute inset-0 bg-gradient-to-br from-brand-primary/10 to-accent-creative/10" />
            <div className="relative z-10">
              <h2 className="text-3xl md:text-5xl font-medium text-white mb-6">
                Ready to Build Something Amazing?
              </h2>
              <p className="text-lg text-text-secondary mb-8">
                Join thousands of developers building the future with KUBO ViBE
              </p>
              <Button
                size="lg"
                onClick={() => navigate('/builder')}
                className="bg-brand-primary hover:bg-brand-hover text-white shadow-glow-purple-lg px-10 py-6 text-lg"
              >
                <Sparkles className="w-5 h-5 mr-2" />
                Get Started Now
              </Button>
            </div>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="relative z-10 border-t border-white/5 bg-background-secondary/50 backdrop-blur-xl">
        <div className="max-w-7xl mx-auto px-6 lg:px-12 py-12">
          <div className="flex flex-col md:flex-row justify-between items-center gap-4">
            <div className="flex items-center gap-3">
              <div className="w-8 h-8 rounded-lg bg-gradient-brand flex items-center justify-center">
                <Sparkles className="w-5 h-5 text-white" />
              </div>
              <span className="text-white font-semibold">KUBO ViBE</span>
            </div>
            <p className="text-sm text-text-muted">
              © 2026 KUBO ViBE. Enterprise AI Development Platform.
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
}