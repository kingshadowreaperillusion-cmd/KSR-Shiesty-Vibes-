import { useState, useRef, useCallback, useEffect } from 'react';
import { toast } from 'sonner';

/**
 * Voice command definitions for IDE actions
 * Maps spoken phrases to command identifiers
 */
const VOICE_COMMANDS = {
  // Code execution
  'run code': 'RUN_CODE',
  'execute code': 'RUN_CODE',
  'run': 'RUN_CODE',
  'execute': 'RUN_CODE',
  
  // File operations
  'save file': 'SAVE_FILE',
  'save': 'SAVE_FILE',
  'new file': 'NEW_FILE',
  'create file': 'NEW_FILE',
  'delete file': 'DELETE_FILE',
  'close file': 'CLOSE_FILE',
  'close tab': 'CLOSE_FILE',
  
  // Navigation
  'go home': 'GO_HOME',
  'go to dashboard': 'GO_HOME',
  'open terminal': 'OPEN_TERMINAL',
  'show terminal': 'OPEN_TERMINAL',
  'hide terminal': 'CLOSE_TERMINAL',
  'close terminal': 'CLOSE_TERMINAL',
  'open preview': 'OPEN_PREVIEW',
  'show preview': 'OPEN_PREVIEW',
  
  // AI/Assistant
  'open chat': 'OPEN_CHAT',
  'show chat': 'OPEN_CHAT',
  'open ai': 'OPEN_AI',
  'show agent': 'OPEN_AGENT',
  'open agent': 'OPEN_AGENT',
  'close chat': 'CLOSE_CHAT',
  'close ai': 'CLOSE_AI',
  
  // Editor
  'toggle dark mode': 'TOGGLE_THEME',
  'zoom in': 'ZOOM_IN',
  'zoom out': 'ZOOM_OUT',
  'format code': 'FORMAT_CODE',
  'undo': 'UNDO',
  'redo': 'REDO',
  'find': 'FIND',
  'search': 'FIND',
  
  // Share/GitHub
  'share project': 'SHARE',
  'push to github': 'GITHUB_PUSH',
  'pull from github': 'GITHUB_PULL',
  'sync github': 'GITHUB_SYNC',
  
  // Collaboration
  'start collab': 'START_COLLAB',
  'open collaboration': 'START_COLLAB',
  'split screen': 'START_COLLAB'
};

/**
 * Custom hook for voice-activated IDE commands
 * Provides hands-free control over IDE features
 */
export const useVoiceCommands = (handlers = {}) => {
  const [isListening, setIsListening] = useState(false);
  const [lastCommand, setLastCommand] = useState(null);
  const [isSupported, setIsSupported] = useState(false);
  const [transcript, setTranscript] = useState('');
  const recognitionRef = useRef(null);
  const continuousMode = useRef(false);

  // Initialize speech recognition
  useEffect(() => {
    if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
      setIsSupported(true);
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
      recognitionRef.current = new SpeechRecognition();
      recognitionRef.current.continuous = false;
      recognitionRef.current.interimResults = true;
      recognitionRef.current.lang = 'en-US';

      recognitionRef.current.onresult = (event) => {
        const current = event.resultIndex;
        const result = event.results[current];
        const text = result[0].transcript.toLowerCase().trim();
        setTranscript(text);
        
        if (result.isFinal) {
          processCommand(text);
        }
      };

      recognitionRef.current.onerror = (event) => {
        console.error('Voice command error:', event.error);
        if (event.error !== 'no-speech') {
          setIsListening(false);
        }
      };

      recognitionRef.current.onend = () => {
        // If in continuous mode, restart
        if (continuousMode.current && isListening) {
          try {
            recognitionRef.current.start();
          } catch (e) {
            setIsListening(false);
          }
        } else {
          setIsListening(false);
        }
      };
    }

    return () => {
      if (recognitionRef.current) {
        recognitionRef.current.stop();
      }
    };
  }, []);

  // Process recognized speech into commands
  const processCommand = useCallback((text) => {
    // Check for exact matches first
    const exactMatch = VOICE_COMMANDS[text];
    if (exactMatch) {
      executeCommand(exactMatch, text);
      return;
    }

    // Check for partial matches
    for (const [phrase, command] of Object.entries(VOICE_COMMANDS)) {
      if (text.includes(phrase)) {
        executeCommand(command, text);
        return;
      }
    }

    // Check for file-specific commands with parameters
    if (text.startsWith('open file ')) {
      const filename = text.replace('open file ', '').trim();
      executeCommand('OPEN_FILE', text, { filename });
      return;
    }

    if (text.startsWith('go to line ')) {
      const lineNum = parseInt(text.replace('go to line ', '').trim());
      if (!isNaN(lineNum)) {
        executeCommand('GO_TO_LINE', text, { line: lineNum });
        return;
      }
    }

    // Unknown command - notify user
    toast.info(`Unknown command: "${text}"`, {
      description: 'Try "run code", "save file", "open terminal"...'
    });
  }, [handlers]);

  // Execute the identified command
  const executeCommand = useCallback((command, originalText, params = {}) => {
    setLastCommand({ command, text: originalText, timestamp: Date.now() });
    
    // Toast feedback
    toast.success(`Voice: ${originalText}`, {
      duration: 1500
    });

    // Execute handler if provided
    const handler = handlers[command];
    if (handler && typeof handler === 'function') {
      try {
        handler(params);
      } catch (e) {
        console.error('Command handler error:', e);
        toast.error('Failed to execute command');
      }
    } else {
      console.log('No handler for command:', command);
    }
  }, [handlers]);

  // Start listening for commands
  const startListening = useCallback((continuous = false) => {
    if (recognitionRef.current && !isListening) {
      continuousMode.current = continuous;
      setTranscript('');
      try {
        recognitionRef.current.start();
        setIsListening(true);
        if (continuous) {
          toast.info('Voice commands active', {
            description: 'Say "run code", "save file", etc.'
          });
        }
      } catch (e) {
        console.error('Failed to start voice recognition:', e);
      }
    }
  }, [isListening]);

  // Stop listening
  const stopListening = useCallback(() => {
    continuousMode.current = false;
    if (recognitionRef.current && isListening) {
      recognitionRef.current.stop();
      setIsListening(false);
    }
  }, [isListening]);

  // Toggle listening
  const toggleListening = useCallback(() => {
    if (isListening) {
      stopListening();
    } else {
      startListening(false);
    }
  }, [isListening, startListening, stopListening]);

  // Enable continuous command mode
  const enableContinuousMode = useCallback(() => {
    startListening(true);
  }, [startListening]);

  return {
    isListening,
    isSupported,
    transcript,
    lastCommand,
    startListening,
    stopListening,
    toggleListening,
    enableContinuousMode,
    AVAILABLE_COMMANDS: Object.keys(VOICE_COMMANDS)
  };
};

export default useVoiceCommands;
