import React from 'react';
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { vscDarkPlus } from 'react-syntax-highlighter/dist/esm/styles/prism';

export const CodePreview = ({ file }) => {
  if (!file) return null;

  const getLanguage = (lang) => {
    const map = {
      javascript: 'javascript',
      typescript: 'typescript',
      jsx: 'jsx',
      tsx: 'tsx',
      python: 'python',
      json: 'json',
      css: 'css',
      html: 'html'
    };
    return map[lang] || 'javascript';
  };

  return (
    <div className="h-full overflow-auto">
      <div className="sticky top-0 bg-background-secondary border-b border-white/10 px-4 py-2 flex items-center justify-between z-10">
        <span className="text-sm font-mono text-brand-electric">{file.path}</span>
        <span className="text-xs text-text-muted">{file.language}</span>
      </div>
      <SyntaxHighlighter
        language={getLanguage(file.language)}
        style={vscDarkPlus}
        customStyle={{
          margin: 0,
          padding: '1rem',
          background: '#13111C',
          fontSize: '0.875rem'
        }}
        showLineNumbers
      >
        {file.content}
      </SyntaxHighlighter>
    </div>
  );
};