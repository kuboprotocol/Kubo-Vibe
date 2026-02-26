import React, { useState, useEffect } from 'react';
import { Play, RefreshCw, ExternalLink, AlertCircle } from 'lucide-react';
import { Button } from './ui/button';

export const AppPreview = ({ files }) => {
  const [previewHtml, setPreviewHtml] = useState('');
  const [error, setError] = useState(null);

  useEffect(() => {
    if (!files || files.length === 0) return;

    try {
      // Find main files
      const htmlFile = files.find(f => f.path.includes('index.html'));
      const jsFiles = files.filter(f => f.language === 'javascript' || f.language === 'jsx');
      const cssFiles = files.filter(f => f.language === 'css');

      // Build preview HTML
      let html = '';

      if (htmlFile) {
        html = htmlFile.content;
      } else {
        html = `
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Preview</title>
  <script crossorigin src="https://unpkg.com/react@18/umd/react.development.js"></script>
  <script crossorigin src="https://unpkg.com/react-dom@18/umd/react-dom.development.js"></script>
  <script src="https://unpkg.com/@babel/standalone/babel.min.js"></script>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body { font-family: system-ui, -apple-system, sans-serif; }
    ${cssFiles.map(f => f.content).join('\n')}
  </style>
</head>
<body>
  <div id="root"></div>
  <script type="text/babel">
    ${jsFiles.map(f => f.content).join('\n')}
  </script>
</body>
</html>`;
      }

      setPreviewHtml(html);
      setError(null);
    } catch (err) {
      console.error('Preview error:', err);
      setError(err.message);
    }
  }, [files]);

  const refreshPreview = () => {
    const iframe = document.getElementById('preview-iframe');
    if (iframe) {
      iframe.src = iframe.src;
    }
  };

  return (
    <div className="h-full flex flex-col">
      <div className="bg-background-secondary border-b border-white/10 px-4 py-2 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <div className="flex gap-1">
            <div className="w-3 h-3 rounded-full bg-accent-error"></div>
            <div className="w-3 h-3 rounded-full bg-accent-warning"></div>
            <div className="w-3 h-3 rounded-full bg-accent-success"></div>
          </div>
          <span className="text-sm text-text-muted ml-4">Preview</span>
        </div>
        <div className="flex gap-2">
          <Button
            size="sm"
            variant="ghost"
            onClick={refreshPreview}
            className="text-text-secondary hover:text-white"
          >
            <RefreshCw className="w-4 h-4" />
          </Button>
          <Button
            size="sm"
            variant="ghost"
            className="text-text-secondary hover:text-white"
          >
            <ExternalLink className="w-4 h-4" />
          </Button>
        </div>
      </div>

      {error ? (
        <div className="flex-1 flex items-center justify-center p-8">
          <div className="text-center">
            <AlertCircle className="w-12 h-12 text-accent-error mx-auto mb-4" />
            <p className="text-text-secondary">{error}</p>
          </div>
        </div>
      ) : (
        <iframe
          id="preview-iframe"
          srcDoc={previewHtml}
          className="flex-1 w-full bg-white"
          sandbox="allow-scripts allow-same-origin"
          title="App Preview"
        />
      )}
    </div>
  );
};