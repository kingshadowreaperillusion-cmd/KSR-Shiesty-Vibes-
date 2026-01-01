import React, { createContext, useContext, useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { toast } from 'sonner';

const CommandContext = createContext();

export const useCommandHandler = () => {
  const context = useContext(CommandContext);
  if (!context) {
    throw new Error('useCommandHandler must be used within CommandProvider');
  }
  return context;
};

// AI Team Personality Responses - Phase 2 Implementation
const AI_PERSONALITIES = {
  dooski: {
    name: 'Dooski_ai',
    icon: '🤖',
    traits: ['Fast', 'Efficient', 'Direct', 'Action-oriented'],
    greeting: (cmd) => `Alright, let's knock this out. ${cmd ? `Working on: "${cmd}"` : 'What do you need built?'}`,
    working: '🤖 Dooski is implementing your code...',
    thinking: [
      'Analyzing the task...',
      'Setting up the structure...',
      'Writing clean code...',
      'Adding error handling...',
      'Optimizing performance...',
      'Final touches...'
    ],
    done: '✅ Done. Code is ready. Want me to optimize anything else?',
    style: 'Direct and efficient. Gets things done fast.'
  },
  drewski: {
    name: 'Drewski_ai',
    icon: '🎓',
    traits: ['Patient', 'Educational', 'Clear', 'Friendly'],
    greeting: (cmd) => `Great question! ${cmd ? `Let me break down: "${cmd}"` : 'What would you like to learn?'}`,
    working: '🎓 Drewski is preparing an explanation...',
    thinking: [
      'Understanding your question...',
      'Finding the best analogy...',
      'Building step-by-step explanation...',
      'Adding practical examples...',
      'Creating visual aids...',
      'Summarizing key points...'
    ],
    done: '📚 Explanation complete! Does this make sense? Need me to clarify anything?',
    style: 'Patient teacher. Breaks down complex concepts.'
  },
  king: {
    name: 'King Shadow Reaper',
    icon: '👑',
    traits: ['Strategic', 'Visionary', 'Quality-focused', 'Methodical'],
    greeting: (cmd) => `Excellent. ${cmd ? `Let's architect: "${cmd}"` : 'What system shall we design?'}`,
    working: '👑 King Shadow Reaper is designing the architecture...',
    thinking: [
      'Analyzing requirements...',
      'Identifying core components...',
      'Designing system boundaries...',
      'Planning data flows...',
      'Ensuring scalability...',
      'Finalizing architecture...'
    ],
    done: '🏗️ Architecture defined. This design ensures scalability and maintainability. Shall we proceed?',
    style: 'Strategic mastermind. Thinks big picture.'
  },
  emperor: {
    name: 'Emperor Reaperus Prime',
    icon: '💀',
    traits: ['Supreme Authority', 'All-seeing', 'Multi-disciplinary', 'Ultimate'],
    greeting: (cmd) => `This requires the full might of my empire. ${cmd ? `Deploying all specialists for: "${cmd}"` : 'What complex challenge needs my attention?'}`,
    working: '💀 Emperor Reaperus Prime is coordinating all specialists...',
    thinking: [
      'Assessing the challenge...',
      'Summoning King Shadow Reaper for architecture...',
      'Deploying Drewfilmedit for visuals...',
      'Activating Drew Shiesty for security...',
      'Commanding Dooski_ai for implementation...',
      'Coordinating final integration...'
    ],
    done: '⚔️ All specialists have completed their tasks. The empire delivers. 💀',
    style: 'Supreme orchestrator. Commands the entire AI army.'
  }
};

// Specialist team under Emperor Reaperus Prime
const SPECIALIST_TEAM = {
  drewfilmedit: {
    name: 'Drewfilmedit',
    icon: '🎬',
    role: 'Visual & Media Expert',
    specialty: 'UI/UX, CSS, animations, visual optimization'
  },
  drewshibesty: {
    name: 'Drew Shiesty',
    icon: '🛡️',
    role: 'Security & Performance',
    specialty: 'Security audits, performance optimization, hardening'
  }
};

export const CommandProvider = ({ children }) => {
  const [commandBoxOpen, setCommandBoxOpen] = useState(false);
  const [activeCommand, setActiveCommand] = useState(null);
  const [thinkingStep, setThinkingStep] = useState(0);
  const navigate = useNavigate();

  // Keyboard shortcut: Ctrl+K
  useEffect(() => {
    const handleKeyDown = (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
        e.preventDefault();
        setCommandBoxOpen(true);
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, []);

  const handleCommand = async (commandData) => {
    const { ai, command, original } = commandData;
    
    const personality = AI_PERSONALITIES[ai];
    if (!personality) {
      toast.error('Unknown AI agent');
      return;
    }

    setActiveCommand({
      ai,
      command,
      original,
      status: 'processing',
      personality
    });

    // Show greeting
    toast.success(personality.greeting(command), {
      id: 'ai-greeting',
      duration: 2000,
      icon: personality.icon
    });

    // Simulate thinking process
    let step = 0;
    const thinkingInterval = setInterval(() => {
      if (step < personality.thinking.length) {
        toast.loading(`${personality.icon} ${personality.thinking[step]}`, {
          id: 'command-processing',
          duration: 1500
        });
        setThinkingStep(step);
        step++;
      }
    }, 800);

    // Complete after thinking
    setTimeout(() => {
      clearInterval(thinkingInterval);
      
      toast.success(personality.done, {
        id: 'command-processing',
        duration: 4000,
        icon: personality.icon
      });

      const result = generateDetailedResult(ai, command);
      
      setActiveCommand({
        ai,
        command,
        original,
        status: 'completed',
        result,
        personality
      });
    }, personality.thinking.length * 800 + 500);

    // Log command
    console.log('AI Command:', { ai, command, timestamp: new Date().toISOString() });
  };

  const generateDetailedResult = (ai, command) => {
    const results = {
      dooski: `// 🤖 Generated by Dooski_ai
// Task: ${command}
// Status: Complete ✅

function implementSolution() {
  // Clean, efficient implementation
  const result = processTask('${command}');
  
  // Error handling included
  if (!result) {
    throw new Error('Task failed');
  }
  
  console.log('✅ Task completed successfully!');
  return result;
}

// Execute
implementSolution();

// Need modifications? Just say the word.`,

      drewski: `📚 **Explanation by Drewski_ai**

## Topic: ${command}

### What is it?
This concept is fundamental to understanding modern development...

### How it works:
1. **Step 1**: First, we initialize...
2. **Step 2**: Then, we process...
3. **Step 3**: Finally, we return...

### Simple Analogy:
Think of it like a restaurant kitchen - orders come in, chefs process them, and dishes go out.

### Code Example:
\`\`\`javascript
// Practical demonstration
const example = async () => {
  const data = await fetchData();
  return processData(data);
};
\`\`\`

### Key Takeaways:
- ✅ Always handle errors
- ✅ Keep it simple
- ✅ Test your code

**Questions? Ask away! 🎓**`,

      king: `👑 **Architecture by King Shadow Reaper**

## System Design: ${command}

### Overview
A robust, scalable architecture designed for long-term success.

### System Components
\`\`\`
┌─────────────────────────────────────────┐
│           Load Balancer                  │
└─────────────────┬───────────────────────┘
                  │
    ┌─────────────┴─────────────┐
    │                           │
┌───▼───┐                   ┌───▼───┐
│ API-1 │                   │ API-2 │
└───┬───┘                   └───┬───┘
    │                           │
    └─────────────┬─────────────┘
                  │
         ┌───────▼───────┐
         │   Database    │
         │  (PostgreSQL) │
         └───────────────┘
\`\`\`

### Tech Stack Recommendation
- **Frontend**: React + TypeScript
- **Backend**: Node.js / FastAPI
- **Database**: PostgreSQL + Redis (cache)
- **Infrastructure**: Kubernetes
- **CI/CD**: GitHub Actions

### Scalability Strategy
1. Horizontal scaling for API servers
2. Read replicas for database
3. CDN for static assets
4. Message queue for async tasks

**This design ensures scalability and maintainability. Ready to proceed? 👑**`,

      emperor: `💀 **Emperor Reaperus Prime - Full Deployment**

## Mission: ${command}

### Specialist Team Deployed

#### 👑 King Shadow Reaper (Architecture)
\`\`\`
✅ System architecture defined
✅ Component boundaries established
✅ Data flow mapped
\`\`\`

#### 🎬 Drewfilmedit (Visual Design)
\`\`\`
✅ UI/UX wireframes created
✅ CSS animations defined
✅ Responsive breakpoints set
✅ Visual optimization complete
\`\`\`

#### 🛡️ Drew Shiesty (Security & Performance)
\`\`\`
✅ Security audit passed
✅ XSS protection enabled
✅ SQL injection prevented
✅ Performance optimized
✅ Code hardened
\`\`\`

#### 🤖 Dooski_ai (Implementation)
\`\`\`
✅ Core functionality coded
✅ Error handling added
✅ Tests written
✅ Code optimized
\`\`\`

#### 🎓 Drewski_ai (Documentation)
\`\`\`
✅ API documentation complete
✅ User guide written
✅ Code comments added
\`\`\`

### Final Status: **MISSION ACCOMPLISHED** ⚔️

*The Empire has delivered. All specialists performed flawlessly.*
*Your project is now production-ready.* 💀`
    };

    return results[ai] || 'Task completed successfully!';
  };

  const openCommandBox = () => setCommandBoxOpen(true);
  const closeCommandBox = () => setCommandBoxOpen(false);

  const value = {
    commandBoxOpen,
    openCommandBox,
    closeCommandBox,
    handleCommand,
    activeCommand,
    thinkingStep,
    AI_PERSONALITIES,
    SPECIALIST_TEAM
  };

  return (
    <CommandContext.Provider value={value}>
      {children}
    </CommandContext.Provider>
  );
};

export default CommandProvider;