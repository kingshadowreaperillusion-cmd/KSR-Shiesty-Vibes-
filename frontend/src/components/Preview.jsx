import React, { useState, useEffect } from 'react';
import { RefreshCw } from 'lucide-react';
import { Button } from './ui/button';

const Preview = ({ project }) => {
  const [previewContent, setPreviewContent] = useState('');
  const [key, setKey] = useState(0);

  useEffect(() => {
    if (project.language === 'html') {
      // Combine HTML, CSS, and JS files
      const htmlFile = project.files.find(f => f.name.endsWith('.html'));
      const cssFile = project.files.find(f => f.name.endsWith('.css'));
      const jsFile = project.files.find(f => f.name.endsWith('.js'));

      let html = htmlFile?.content || '<h1>No HTML file found</h1>';

      if (cssFile) {
        html = html.replace(
          '</head>',
          `<style>${cssFile.content}</style></head>`
        );
      }

      if (jsFile) {
        html = html.replace(
          '</body>',
          `<script>${jsFile.content}</script></body>`
        );
      }

      setPreviewContent(html);
    }
  }, [project]);

  const handleRefresh = () => {
    setKey(prev => prev + 1);
  };

  return (
    <div className="h-full flex flex-col bg-slate-900">
      <div className="h-10 bg-slate-900 border-b border-slate-800 flex items-center justify-between px-4">
        <span className="text-sm text-slate-300 font-medium">Preview</span>
        <Button
          variant="ghost"
          size="icon"
          className="h-6 w-6 hover:bg-slate-800"
          onClick={handleRefresh}
        >
          <RefreshCw className="h-3 w-3 text-slate-400" />
        </Button>
      </div>
      <div className="flex-1 bg-white overflow-hidden">
        {project.language === 'html' ? (
          <iframe
            key={key}
            srcDoc={previewContent}
            title="preview"
            className="w-full h-full border-none"
            sandbox="allow-scripts"
          />
        ) : (
          <div className="flex items-center justify-center h-full bg-slate-950">
            <p className="text-slate-500">Preview available for HTML projects only</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default Preview;