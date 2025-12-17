import React from 'react';
import { Button } from './ui/button';
import { Command } from 'lucide-react';
import { useCommandHandler } from './CommandHandler';

const CommandButton = () => {
  const { openCommandBox } = useCommandHandler();

  return (
    <Button
      onClick={openCommandBox}
      className="fixed bottom-6 left-6 z-50 h-14 w-14 rounded-full bg-gradient-to-r from-purple-600 to-blue-600 hover:from-purple-500 hover:to-blue-500 shadow-lg shadow-purple-500/50 transition-all hover:scale-110"
      size="icon"
      title="Open Command Box (Ctrl+K)"
    >
      <Command className="h-6 w-6 text-white" />
    </Button>
  );
};

export default CommandButton;
