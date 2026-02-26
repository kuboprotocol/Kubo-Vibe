// App Templates for Quick Generation
export const APP_TEMPLATES = {
  'todo': {
    name: 'Todo App',
    description: 'Task management app with add, complete, and delete',
    prompt: 'Create a beautiful todo app with dark mode, ability to add tasks, mark as complete, delete tasks, and filter by all/active/completed',
    icon: '✅'
  },
  'counter': {
    name: 'Counter App',
    description: 'Simple counter with increment/decrement',
    prompt: 'Create a modern counter app with increment, decrement, and reset buttons. Use gradients and animations.',
    icon: '🔢'
  },
  'calculator': {
    name: 'Calculator',
    description: 'Basic calculator with operations',
    prompt: 'Create a calculator app with number pad, basic operations (+, -, *, /), clear, and equals. Make it look like iOS calculator.',
    icon: '🧮'
  },
  'weather': {
    name: 'Weather App',
    description: 'Weather dashboard with forecast',
    prompt: 'Create a weather app with current weather display, 5-day forecast cards, temperature toggle (C/F), and beautiful weather icons',
    icon: '🌤️'
  },
  'timer': {
    name: 'Pomodoro Timer',
    description: 'Focus timer with breaks',
    prompt: 'Create a Pomodoro timer with 25min work sessions, 5min breaks, circular progress indicator, start/pause/reset buttons',
    icon: '⏱️'
  },
  'notes': {
    name: 'Notes App',
    description: 'Note taking with markdown',
    prompt: 'Create a notes app with sidebar list, rich text editor, add/delete notes, search functionality, and auto-save',
    icon: '📝'
  },
  'quiz': {
    name: 'Quiz App',
    description: 'Interactive quiz game',
    prompt: 'Create a quiz app with multiple choice questions, score tracking, progress bar, and results screen with confetti animation',
    icon: '❓'
  },
  'expense': {
    name: 'Expense Tracker',
    description: 'Track income and expenses',
    prompt: 'Create an expense tracker with add transaction form, income/expense categorization, balance display, and transaction history list',
    icon: '💰'
  },
  'music': {
    name: 'Music Player',
    description: 'Audio player interface',
    prompt: 'Create a music player UI with play/pause, skip, volume control, progress bar, playlist, and album art display',
    icon: '🎵'
  },
  'chat': {
    name: 'Chat Interface',
    description: 'Messaging app UI',
    prompt: 'Create a chat interface with message list, input field, send button, timestamp, user avatars, and typing indicator',
    icon: '💬'
  },
  'ecommerce': {
    name: 'Product Catalog',
    description: 'Product listing and cart',
    prompt: 'Create an e-commerce product catalog with grid layout, product cards, add to cart, cart sidebar, and checkout summary',
    icon: '🛒'
  },
  'dashboard': {
    name: 'Analytics Dashboard',
    description: 'Data visualization dashboard',
    prompt: 'Create an analytics dashboard with stat cards, charts, tables, and filters. Use purple theme and dark mode.',
    icon: '📊'
  }
};

export const FEATURE_TEMPLATES = {
  auth: {
    name: 'Authentication',
    description: 'Login/Register with JWT',
    files: [
      {
        path: 'components/LoginForm.js',
        content: `// Login Form Component
const LoginForm = () => {
  const [email, setEmail] = React.useState('');
  const [password, setPassword] = React.useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    console.log('Login:', { email, password });
    // Add API call here
  };

  return (
    <form onSubmit={handleSubmit} className="max-w-md mx-auto p-8 bg-white rounded-lg shadow-lg">
      <h2 className="text-2xl font-bold mb-6">Login</h2>
      <input
        type="email"
        value={email}
        onChange={(e) => setEmail(e.target.value)}
        placeholder="Email"
        className="w-full p-3 mb-4 border rounded"
        required
      />
      <input
        type="password"
        value={password}
        onChange={(e) => setPassword(e.target.value)}
        placeholder="Password"
        className="w-full p-3 mb-4 border rounded"
        required
      />
      <button type="submit" className="w-full p-3 bg-purple-600 text-white rounded hover:bg-purple-700">
        Login
      </button>
    </form>
  );
};`
      }
    ]
  },
  darkMode: {
    name: 'Dark Mode Toggle',
    description: 'Theme switcher component',
    code: `
const DarkModeToggle = () => {
  const [dark, setDark] = React.useState(false);
  
  React.useEffect(() => {
    document.body.classList.toggle('dark', dark);
  }, [dark]);
  
  return (
    <button 
      onClick={() => setDark(!dark)}
      className="p-2 rounded-full bg-gray-200 dark:bg-gray-800"
    >
      {dark ? '🌙' : '☀️'}
    </button>
  );
};`
  }
};
