import React, { useState } from 'react';
import { ChevronRight, ChevronDown, FileText, Folder } from 'lucide-react';

export const FileTree = ({ files, onSelectFile, selectedFile }) => {
  const [expanded, setExpanded] = useState({});

  // Group files by directory
  const fileTree = files.reduce((acc, file) => {
    const parts = file.path.split('/');
    let current = acc;
    
    parts.forEach((part, index) => {
      if (index === parts.length - 1) {
        // File
        if (!current.files) current.files = [];
        current.files.push(file);
      } else {
        // Directory
        if (!current.dirs) current.dirs = {};
        if (!current.dirs[part]) {
          current.dirs[part] = {};
        }
        current = current.dirs[part];
      }
    });
    
    return acc;
  }, {});

  const toggleExpand = (path) => {
    setExpanded(prev => ({ ...prev, [path]: !prev[path] }));
  };

  const renderTree = (node, path = '') => {
    const dirs = node.dirs || {};
    const nodeFiles = node.files || [];

    return (
      <div>
        {/* Directories */}
        {Object.keys(dirs).map(dirName => {
          const dirPath = path ? `${path}/${dirName}` : dirName;
          const isExpanded = expanded[dirPath];

          return (
            <div key={dirPath}>
              <div
                onClick={() => toggleExpand(dirPath)}
                className="flex items-center gap-2 px-3 py-2 hover:bg-white/5 cursor-pointer text-sm text-text-secondary"
              >
                {isExpanded ? (
                  <ChevronDown className="w-4 h-4" />
                ) : (
                  <ChevronRight className="w-4 h-4" />
                )}
                <Folder className="w-4 h-4 text-accent-cyan" />
                <span className="font-medium">{dirName}</span>
              </div>
              {isExpanded && (
                <div className="ml-4">
                  {renderTree(dirs[dirName], dirPath)}
                </div>
              )}
            </div>
          );
        })}

        {/* Files */}
        {nodeFiles.map(file => (
          <div
            key={file.path}
            onClick={() => onSelectFile(file)}
            className={`flex items-center gap-2 px-3 py-2 hover:bg-white/5 cursor-pointer text-sm ${
              selectedFile?.path === file.path
                ? 'bg-brand-primary/20 text-brand-electric'
                : 'text-text-secondary'
            }`}
          >
            <FileText className="w-4 h-4" />
            <span>{file.path.split('/').pop()}</span>
          </div>
        ))}
      </div>
    );
  };

  return (
    <div className="glass-card p-4 h-full overflow-auto">
      <h3 className="text-sm font-semibold text-white mb-3 uppercase tracking-wider">Files</h3>
      {renderTree(fileTree)}
    </div>
  );
};