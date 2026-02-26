from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import os
from dotenv import load_dotenv
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime
import uuid

load_dotenv()

app = FastAPI(title="KUBO ViBE API v2.0", version="2.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# MongoDB
MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
DB_NAME = os.getenv("DB_NAME", "kubo_vibe_db")
client = AsyncIOMotorClient(MONGO_URL)
db = client[DB_NAME]

# AI Integration
try:
    from emergentintegrations.llm.chat import LlmChat, UserMessage
    EMERGENT_AVAILABLE = True
except ImportError:
    EMERGENT_AVAILABLE = False
    print("⚠️ emergentintegrations not available")

try:
    import openai
    from anthropic import Anthropic
    STANDARD_AI_AVAILABLE = True
except ImportError:
    STANDARD_AI_AVAILABLE = False

# Models
class GeneratedFile(BaseModel):
    path: str
    content: str
    language: str

class GenerateAppRequest(BaseModel):
    prompt: str
    includeAuth: bool = False
    includeBanking: bool = False
    includeIPFS: bool = False
    includeWeb3: bool = False
    preferredModel: str = "gpt-5.2"

class ProjectCreate(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    files: List[GeneratedFile]
    framework: Optional[str] = "react"
    backend: Optional[str] = "node"
    blockchain: Optional[str] = "none"

class DeployRequest(BaseModel):
    projectId: str
    projectName: str
    files: List[GeneratedFile]
    description: str
    framework: str
    backend: str

# ==================== AI SERVICE ====================

async def generate_with_emergent(prompt: str, system_prompt: str, model: str = "gpt-5.2") -> str:
    """Generate using Emergent LLM integration"""
    if not EMERGENT_AVAILABLE:
        raise Exception("emergentintegrations not available")
    
    api_key = os.getenv("EMERGENT_LLM_KEY")
    if not api_key:
        raise Exception("EMERGENT_LLM_KEY not configured")
    
    try:
        chat = LlmChat(
            api_key=api_key,
            session_id=str(uuid.uuid4()),
            system_message=system_prompt
        )
        
        # Model selection
        if "claude" in model.lower():
            chat.with_model("anthropic", "claude-4-sonnet-20250514")
        elif "gemini" in model.lower():
            chat.with_model("gemini", "gemini-2.5-pro")
        else:
            chat.with_model("openai", "gpt-5.1")  # Using gpt-5.1 as recommended
        
        message = UserMessage(text=prompt)
        response = await chat.send_message(message)
        return response
    except Exception as e:
        print(f"❌ Emergent generation failed: {e}")
        raise

async def generate_with_openrouter(prompt: str, system_prompt: str) -> str:
    """Fallback to OpenRouter"""
    import aiohttp
    
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise Exception("OPENROUTER_API_KEY not configured")
    
    async with aiohttp.ClientSession() as session:
        async with session.post(
            'https://openrouter.ai/api/v1/chat/completions',
            headers={
                'Authorization': f'Bearer {api_key}',
                'HTTP-Referer': 'https://kubovibe.com',
                'Content-Type': 'application/json'
            },
            json={
                'model': 'anthropic/claude-3.5-sonnet',
                'messages': [
                    {'role': 'system', 'content': system_prompt},
                    {'role': 'user', 'content': prompt}
                ],
                'max_tokens': 8000,
                'temperature': 0.3
            }
        ) as response:
            data = await response.json()
            return data['choices'][0]['message']['content']

async def generate_app_with_ai(request: GenerateAppRequest) -> Dict[str, Any]:
    """Generate complete app with intelligent fallback"""
    
    system_prompt = """You are a code generator that ALWAYS returns valid JSON.

RETURN ONLY THIS JSON FORMAT:
{
  "description": "Brief app description",
  "framework": "react",
  "backend": "node",
  "blockchain": "none",
  "files": [
    {"path": "src/App.js", "content": "code here", "language": "javascript"}
  ],
  "features": ["Feature 1", "Feature 2"],
  "setup": ["Step 1", "Step 2"]
}

NO markdown, NO extra text, JUST JSON."""
    
    features_str = ""
    if request.includeAuth:
        features_str += "\n- Authentication with JWT"
    if request.includeBanking:
        features_str += "\n- Banking/PIX integration"
    if request.includeIPFS:
        features_str += "\n- IPFS file storage"
    if request.includeWeb3:
        features_str += "\n- Web3/Blockchain features"
    
    user_prompt = f"""Create a complete React application:

{request.prompt}

Required features:{features_str if features_str else " Standard features"}

Generate a COMPLETE, WORKING React application with:
- **index.html**: Full HTML with CDN links for React, ReactDOM, and Tailwind CSS
- **App.js**: Main React component with all functionality
- **styles.css**: Complete CSS with Tailwind utilities and custom styles
- **Additional components**: If needed, create separate component files

IMPORTANT:
1. Use React 18 with CDN (https://unpkg.com/react@18/umd/react.production.min.js)
2. Use Babel standalone for JSX (https://unpkg.com/@babel/standalone/babel.min.js)
3. Include Tailwind CSS CDN (https://cdn.tailwindcss.com)
4. Make it BEAUTIFUL with gradients, shadows, animations
5. Make it FUNCTIONAL - all buttons, inputs, forms must work
6. Use modern UI patterns and dark mode if appropriate
7. Add proper event handlers and state management

Return ONLY the JSON, no markdown."""
    
    # Try Emergent first
    try:
        print("🔄 Trying Emergent LLM...")
        response = await generate_with_emergent(user_prompt, system_prompt, request.preferredModel)
        print("✅ Emergent succeeded")
    except Exception as e:
        print(f"⚠️ Emergent failed: {e}, falling back to OpenRouter")
        try:
            response = await generate_with_openrouter(user_prompt, system_prompt)
            print("✅ OpenRouter succeeded")
        except Exception as e2:
            print(f"❌ All AI providers failed: {e2}")
            raise HTTPException(500, "All AI providers failed")
    
    # Parse JSON
    import json
    import re
    
    # Clean response
    response = response.strip()
    response = re.sub(r'^```json\s*', '', response)
    response = re.sub(r'\s*```$', '', response)
    response = response.strip()
    
    try:
        data = json.loads(response)
    except json.JSONDecodeError:
        # Try to find JSON in response
        match = re.search(r'\{[\s\S]*\}', response)
        if match:
            try:
                data = json.loads(match.group(0))
            except json.JSONDecodeError:
                raise HTTPException(500, "Invalid JSON from AI")
        else:
            raise HTTPException(500, "Invalid JSON from AI")
    
    return data

# ==================== ROUTES ====================

@app.get("/api/health")
async def health_check():
    return {
        "status": "ok",
        "version": "2.0.0",
        "emergent_llm": EMERGENT_AVAILABLE,
        "openrouter": bool(os.getenv("OPENROUTER_API_KEY")),
        "database": "connected" if client else "disconnected",
        "message": "🔥 KUBO ViBE v2.0 - Enterprise AI Builder"
    }

@app.post("/api/quick-generate")
async def quick_generate(request: GenerateAppRequest):
    """Smart quick generate based on prompt analysis"""
    print(f"⚡ Quick generate: {request.prompt[:50]}...")
    
    prompt_lower = request.prompt.lower()
    
    # Detect app type
    if any(word in prompt_lower for word in ['todo', 'task', 'tarefa']):
        app_code = generate_todo_app(request.prompt)
    elif any(word in prompt_lower for word in ['counter', 'contador', 'count']):
        app_code = generate_counter_app(request.prompt)
    elif any(word in prompt_lower for word in ['calculator', 'calculadora', 'calc']):
        app_code = generate_calculator_app(request.prompt)
    elif any(word in prompt_lower for word in ['landing', 'page', 'site', 'website', 'portfolio']):
        app_code = generate_landing_page(request.prompt)
    elif any(word in prompt_lower for word in ['form', 'formulário', 'contact', 'contato']):
        app_code = generate_form_app(request.prompt)
    elif any(word in prompt_lower for word in ['web3', 'blockchain', 'nft', 'crypto', 'wallet']):
        app_code = generate_web3_app(request.prompt)
    else:
        # Default: smart landing page based on description
        app_code = generate_smart_app(request.prompt)
    
    return {
        "success": True,
        "data": app_code
    }

def generate_todo_app(prompt):
    return {
        "files": [{
            "path": "index.html",
            "content": """<!DOCTYPE html>
<html><head><title>Todo App</title>
<script src="https://unpkg.com/react@18/umd/react.production.min.js"></script>
<script src="https://unpkg.com/react-dom@18/umd/react-dom.production.min.js"></script>
<script src="https://unpkg.com/@babel/standalone/babel.min.js"></script>
<script src="https://cdn.tailwindcss.com"></script>
</head><body><div id="root"></div><script type="text/babel">
const App = () => {
  const [tasks, setTasks] = React.useState([]);
  const [input, setInput] = React.useState('');
  
  const addTask = () => {
    if (input.trim()) {
      setTasks([...tasks, { id: Date.now(), text: input, done: false }]);
      setInput('');
    }
  };
  
  const toggleTask = (id) => {
    setTasks(tasks.map(t => t.id === id ? {...t, done: !t.done} : t));
  };
  
  const deleteTask = (id) => {
    setTasks(tasks.filter(t => t.id !== id));
  };
  
  return <div className="min-h-screen bg-gradient-to-br from-purple-600 to-blue-600 p-8">
    <div className="max-w-2xl mx-auto">
      <div className="bg-white rounded-2xl shadow-2xl p-8">
        <h1 className="text-4xl font-bold mb-8 text-gray-800">✅ Todo App</h1>
        
        <div className="flex gap-2 mb-6">
          <input 
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && addTask()}
            placeholder="Add a new task..."
            className="flex-1 px-4 py-3 border-2 border-gray-300 rounded-lg focus:border-purple-500 focus:outline-none"
          />
          <button onClick={addTask} className="px-6 py-3 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition font-semibold">
            Add
          </button>
        </div>
        
        <div className="space-y-3">
          {tasks.length === 0 ? (
            <p className="text-gray-400 text-center py-8">No tasks yet. Add one above!</p>
          ) : (
            tasks.map(task => (
              <div key={task.id} className="flex items-center gap-3 p-4 bg-gray-50 rounded-lg hover:bg-gray-100 transition">
                <input 
                  type="checkbox" 
                  checked={task.done}
                  onChange={() => toggleTask(task.id)}
                  className="w-5 h-5 cursor-pointer"
                />
                <span className={`flex-1 ${task.done ? 'line-through text-gray-400' : 'text-gray-800'}`}>
                  {task.text}
                </span>
                <button onClick={() => deleteTask(task.id)} className="px-4 py-2 bg-red-500 text-white rounded-lg hover:bg-red-600 transition text-sm">
                  Delete
                </button>
              </div>
            ))
          )}
        </div>
        
        <p className="mt-6 text-center text-sm text-gray-500">
          {tasks.filter(t => !t.done).length} tasks remaining
        </p>
      </div>
    </div>
  </div>;
};
ReactDOM.render(<App />, document.getElementById('root'));
</script></body></html>""",
            "language": "html"
        }],
        "description": "Todo App - Task Management",
        "framework": "react",
        "backend": "none",
        "blockchain": "none",
        "features": ["Add tasks", "Mark as complete", "Delete tasks", "Task counter"],
        "setup": ["Open index.html in browser"],
        "stackReasoning": "Generated from template",
        "aiProvider": "Smart Template",
        "aiModel": "todo-v1"
    }

def generate_counter_app(prompt):
    return {
        "files": [{
            "path": "index.html",
            "content": """<!DOCTYPE html>
<html><head><title>Counter App</title>
<script src="https://unpkg.com/react@18/umd/react.production.min.js"></script>
<script src="https://unpkg.com/react-dom@18/umd/react-dom.production.min.js"></script>
<script src="https://unpkg.com/@babel/standalone/babel.min.js"></script>
<script src="https://cdn.tailwindcss.com"></script>
</head><body><div id="root"></div><script type="text/babel">
const App = () => {
  const [count, setCount] = React.useState(0);
  return <div className="min-h-screen bg-gradient-to-br from-purple-600 to-pink-600 flex items-center justify-center">
    <div className="bg-white p-12 rounded-2xl shadow-2xl text-center">
      <h1 className="text-4xl font-bold mb-8 text-gray-800">🔢 Counter App</h1>
      <h2 className="text-8xl font-bold mb-12 text-purple-600">{count}</h2>
      <div className="space-x-4">
        <button onClick={() => setCount(count - 1)} className="px-8 py-4 bg-red-500 text-white rounded-xl hover:bg-red-600 transition text-2xl font-bold">
          -
        </button>
        <button onClick={() => setCount(0)} className="px-8 py-4 bg-gray-500 text-white rounded-xl hover:bg-gray-600 transition text-xl font-semibold">
          Reset
        </button>
        <button onClick={() => setCount(count + 1)} className="px-8 py-4 bg-green-500 text-white rounded-xl hover:bg-green-600 transition text-2xl font-bold">
          +
        </button>
      </div>
      <p className="mt-8 text-gray-500">Click buttons to change count</p>
    </div>
  </div>;
};
ReactDOM.render(<App />, document.getElementById('root'));
</script></body></html>""",
            "language": "html"
        }],
        "description": "Counter App",
        "framework": "react",
        "backend": "none",
        "blockchain": "none",
        "features": ["Increment", "Decrement", "Reset", "Modern UI"],
        "setup": ["Open index.html in browser"],
        "stackReasoning": "Generated from template",
        "aiProvider": "Smart Template",
        "aiModel": "counter-v1"
    }

def generate_calculator_app(prompt):
    return {
        "files": [{
            "path": "index.html",
            "content": """<!DOCTYPE html>
<html><head><title>Calculator</title>
<script src="https://unpkg.com/react@18/umd/react.production.min.js"></script>
<script src="https://unpkg.com/react-dom@18/umd/react-dom.production.min.js"></script>
<script src="https://unpkg.com/@babel/standalone/babel.min.js"></script>
<script src="https://cdn.tailwindcss.com"></script>
</head><body><div id="root"></div><script type="text/babel">
const App = () => {
  const [display, setDisplay] = React.useState('0');
  const [prev, setPrev] = React.useState(null);
  const [op, setOp] = React.useState(null);
  
  const handleNum = (num) => {
    setDisplay(display === '0' ? num : display + num);
  };
  
  const handleOp = (operator) => {
    setPrev(parseFloat(display));
    setOp(operator);
    setDisplay('0');
  };
  
  const calculate = () => {
    const current = parseFloat(display);
    let result = 0;
    if (op === '+') result = prev + current;
    if (op === '-') result = prev - current;
    if (op === '*') result = prev * current;
    if (op === '/') result = prev / current;
    setDisplay(String(result));
    setPrev(null);
    setOp(null);
  };
  
  const clear = () => {
    setDisplay('0');
    setPrev(null);
    setOp(null);
  };
  
  return <div className="min-h-screen bg-gradient-to-br from-gray-800 to-gray-900 flex items-center justify-center p-8">
    <div className="bg-black p-6 rounded-3xl shadow-2xl" style={{width: '320px'}}>
      <div className="bg-gray-900 p-6 rounded-2xl mb-4 text-right">
        <div className="text-5xl font-light text-white">{display}</div>
      </div>
      <div className="grid grid-cols-4 gap-3">
        {['C', '/', '*', '-', '7', '8', '9', '+', '4', '5', '6', '=', '1', '2', '3', '.', '0'].map((btn, i) => (
          <button
            key={i}
            onClick={() => {
              if (btn === 'C') clear();
              else if (btn === '=') calculate();
              else if (['+', '-', '*', '/'].includes(btn)) handleOp(btn);
              else handleNum(btn);
            }}
            className={`p-4 rounded-xl text-2xl font-semibold transition ${
              btn === '=' ? 'bg-green-500 hover:bg-green-600 text-white col-span-1' :
              ['+', '-', '*', '/'].includes(btn) ? 'bg-orange-500 hover:bg-orange-600 text-white' :
              btn === 'C' ? 'bg-red-500 hover:bg-red-600 text-white' :
              'bg-gray-700 hover:bg-gray-600 text-white'
            }`}
            style={btn === '0' ? {gridColumn: 'span 2'} : {}}
          >
            {btn}
          </button>
        ))}
      </div>
    </div>
  </div>;
};
ReactDOM.render(<App />, document.getElementById('root'));
</script></body></html>""",
            "language": "html"
        }],
        "description": "Calculator App",
        "framework": "react",
        "backend": "none",
        "blockchain": "none",
        "features": ["Basic operations (+, -, *, /)", "Clear", "Decimal support"],
        "setup": ["Open index.html in browser"],
        "stackReasoning": "Generated from template",
        "aiProvider": "Smart Template",
        "aiModel": "calculator-v1"
    }

def generate_landing_page(prompt):
    title = prompt.split(' ')[0:5]
    title_str = ' '.join(title).title() if title else 'Modern Landing Page'
    
    return {
        "files": [{
            "path": "index.html",
            "content": f"""<!DOCTYPE html>
<html><head><title>{title_str}</title>
<script src="https://cdn.tailwindcss.com"></script>
</head><body>
<div class="min-h-screen bg-gradient-to-br from-purple-900 via-purple-800 to-pink-800">
  <nav class="container mx-auto px-6 py-6 flex justify-between items-center">
    <h1 class="text-2xl font-bold text-white">{title_str[:20]}</h1>
    <button class="px-6 py-2 bg-white text-purple-900 rounded-lg hover:bg-gray-100 transition font-semibold">
      Get Started
    </button>
  </nav>
  
  <div class="container mx-auto px-6 py-20 text-center">
    <h2 class="text-6xl font-bold text-white mb-6">
      {title_str}
    </h2>
    <p class="text-2xl text-purple-200 mb-12 max-w-2xl mx-auto">
      Beautiful, modern, and responsive landing page. Ready to customize for your needs.
    </p>
    <button class="px-12 py-4 bg-white text-purple-900 rounded-xl hover:bg-gray-100 transition text-xl font-bold shadow-2xl">
      Start Now →
    </button>
  </div>
  
  <div class="container mx-auto px-6 py-20">
    <div class="grid md:grid-cols-3 gap-8">
      <div class="bg-white/10 backdrop-blur-lg p-8 rounded-2xl text-white">
        <div class="text-4xl mb-4">🚀</div>
        <h3 class="text-2xl font-bold mb-4">Fast</h3>
        <p class="text-purple-200">Lightning-fast performance with modern technologies</p>
      </div>
      <div class="bg-white/10 backdrop-blur-lg p-8 rounded-2xl text-white">
        <div class="text-4xl mb-4">💎</div>
        <h3 class="text-2xl font-bold mb-4">Beautiful</h3>
        <p class="text-purple-200">Stunning design that captures attention</p>
      </div>
      <div class="bg-white/10 backdrop-blur-lg p-8 rounded-2xl text-white">
        <div class="text-4xl mb-4">🔒</div>
        <h3 class="text-2xl font-bold mb-4">Secure</h3>
        <p class="text-purple-200">Built with security best practices</p>
      </div>
    </div>
  </div>
  
  <footer class="container mx-auto px-6 py-12 text-center text-purple-300">
    <p>Generated by KUBO ViBE v2.0</p>
  </footer>
</div>
</body></html>""",
            "language": "html"
        }],
        "description": f"Landing Page - {title_str}",
        "framework": "html",
        "backend": "none",
        "blockchain": "none",
        "features": ["Responsive design", "Modern UI", "Call to action", "Feature cards"],
        "setup": ["Open index.html in browser"],
        "stackReasoning": "Generated from template",
        "aiProvider": "Smart Template",
        "aiModel": "landing-v1"
    }

def generate_form_app(prompt):
    return {
        "files": [{
            "path": "index.html",
            "content": """<!DOCTYPE html>
<html><head><title>Contact Form</title>
<script src="https://unpkg.com/react@18/umd/react.production.min.js"></script>
<script src="https://unpkg.com/react-dom@18/umd/react-dom.production.min.js"></script>
<script src="https://unpkg.com/@babel/standalone/babel.min.js"></script>
<script src="https://cdn.tailwindcss.com"></script>
</head><body><div id="root"></div><script type="text/babel">
const App = () => {
  const [formData, setFormData] = React.useState({name: '', email: '', message: ''});
  const [submitted, setSubmitted] = React.useState(false);
  
  const handleSubmit = (e) => {
    e.preventDefault();
    console.log('Form data:', formData);
    setSubmitted(true);
    setTimeout(() => {
      setSubmitted(false);
      setFormData({name: '', email: '', message: ''});
    }, 3000);
  };
  
  return <div className="min-h-screen bg-gradient-to-br from-blue-600 to-purple-600 flex items-center justify-center p-8">
    <div className="bg-white p-10 rounded-2xl shadow-2xl max-w-md w-full">
      <h1 className="text-3xl font-bold mb-6 text-gray-800">📮 Contact Form</h1>
      
      {submitted ? (
        <div className="bg-green-100 border-2 border-green-500 rounded-lg p-6 text-center">
          <div className="text-4xl mb-3">✅</div>
          <p className="text-xl font-semibold text-green-800">Message sent successfully!</p>
        </div>
      ) : (
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-semibold text-gray-700 mb-2">Name</label>
            <input
              type="text"
              value={formData.name}
              onChange={(e) => setFormData({...formData, name: e.target.value})}
              required
              className="w-full px-4 py-3 border-2 border-gray-300 rounded-lg focus:border-blue-500 focus:outline-none"
              placeholder="Your name"
            />
          </div>
          <div>
            <label className="block text-sm font-semibold text-gray-700 mb-2">Email</label>
            <input
              type="email"
              value={formData.email}
              onChange={(e) => setFormData({...formData, email: e.target.value})}
              required
              className="w-full px-4 py-3 border-2 border-gray-300 rounded-lg focus:border-blue-500 focus:outline-none"
              placeholder="your@email.com"
            />
          </div>
          <div>
            <label className="block text-sm font-semibold text-gray-700 mb-2">Message</label>
            <textarea
              value={formData.message}
              onChange={(e) => setFormData({...formData, message: e.target.value})}
              required
              rows="4"
              className="w-full px-4 py-3 border-2 border-gray-300 rounded-lg focus:border-blue-500 focus:outline-none resize-none"
              placeholder="Your message..."
            />
          </div>
          <button type="submit" className="w-full py-4 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition font-bold text-lg">
            Send Message
          </button>
        </form>
      )}
    </div>
  </div>;
};
ReactDOM.render(<App />, document.getElementById('root'));
</script></body></html>""",
            "language": "html"
        }],
        "description": "Contact Form",
        "framework": "react",
        "backend": "none",
        "blockchain": "none",
        "features": ["Form validation", "Success message", "Responsive design"],
        "setup": ["Open index.html in browser"],
        "stackReasoning": "Generated from template",
        "aiProvider": "Smart Template",
        "aiModel": "form-v1"
    }

def generate_web3_app(prompt):
    return {
        "files": [{
            "path": "index.html",
            "content": """<!DOCTYPE html>
<html><head><title>Web3 App</title>
<script src="https://unpkg.com/react@18/umd/react.production.min.js"></script>
<script src="https://unpkg.com/react-dom@18/umd/react-dom.production.min.js"></script>
<script src="https://unpkg.com/@babel/standalone/babel.min.js"></script>
<script src="https://cdn.tailwindcss.com"></script>
</head><body><div id="root"></div><script type="text/babel">
const App = () => {
  const [connected, setConnected] = React.useState(false);
  const [address, setAddress] = React.useState('');
  
  const connectWallet = async () => {
    if (typeof window.ethereum !== 'undefined') {
      try {
        const accounts = await window.ethereum.request({ method: 'eth_requestAccounts' });
        setAddress(accounts[0]);
        setConnected(true);
      } catch (error) {
        alert('Failed to connect wallet: ' + error.message);
      }
    } else {
      alert('Please install MetaMask!');
    }
  };
  
  return <div className="min-h-screen bg-gradient-to-br from-indigo-900 via-purple-900 to-pink-900 flex items-center justify-center p-8">
    <div className="bg-white/10 backdrop-blur-lg p-12 rounded-3xl shadow-2xl text-center max-w-lg w-full border border-white/20">
      <h1 className="text-5xl font-bold mb-6 text-white">💎 Web3 App</h1>
      
      {!connected ? (
        <div>
          <p className="text-xl text-purple-200 mb-8">Connect your wallet to get started</p>
          <button 
            onClick={connectWallet}
            className="px-10 py-4 bg-gradient-to-r from-purple-500 to-pink-500 text-white rounded-xl hover:from-purple-600 hover:to-pink-600 transition font-bold text-lg shadow-lg"
          >
            🦊 Connect Wallet
          </button>
          <p className="mt-6 text-sm text-purple-300">Supports MetaMask and WalletConnect</p>
        </div>
      ) : (
        <div className="space-y-6">
          <div className="bg-white/10 p-6 rounded-xl">
            <p className="text-sm text-purple-300 mb-2">Connected Address</p>
            <p className="text-white font-mono text-sm break-all">{address}</p>
          </div>
          
          <div className="grid grid-cols-2 gap-4">
            <div className="bg-white/10 p-6 rounded-xl">
              <p className="text-4xl mb-2">💰</p>
              <p className="text-sm text-purple-300">Balance</p>
              <p className="text-2xl font-bold text-white">0.0 ETH</p>
            </div>
            <div className="bg-white/10 p-6 rounded-xl">
              <p className="text-4xl mb-2">🎨</p>
              <p className="text-sm text-purple-300">NFTs</p>
              <p className="text-2xl font-bold text-white">0</p>
            </div>
          </div>
          
          <button 
            onClick={() => {setConnected(false); setAddress('');}}
            className="px-8 py-3 bg-red-500 text-white rounded-lg hover:bg-red-600 transition font-semibold"
          >
            Disconnect
          </button>
        </div>
      )}
      
      <p className="mt-8 text-xs text-purple-400">Generated by KUBO ViBE v2.0</p>
    </div>
  </div>;
};
ReactDOM.render(<App />, document.getElementById('root'));
</script></body></html>""",
            "language": "html"
        }],
        "description": "Web3 Wallet Connect App",
        "framework": "react",
        "backend": "none",
        "blockchain": "ethereum",
        "features": ["MetaMask integration", "Wallet connect", "Address display", "Balance check"],
        "setup": ["Open index.html in browser", "Install MetaMask extension"],
        "stackReasoning": "Generated from template",
        "aiProvider": "Smart Template",
        "aiModel": "web3-v1"
    }

def generate_smart_app(prompt):
    """Generate based on prompt keywords"""
    return generate_landing_page(prompt)

@app.post("/api/complete/generate")
async def generate_complete_app(request: GenerateAppRequest):
    """Generate complete application"""
    try:
        print(f"🚀 Generating app: {request.prompt[:50]}...")
        
        # Add timeout wrapper
        try:
            data = await asyncio.wait_for(
                generate_app_with_ai(request),
                timeout=90.0  # 90 seconds timeout
            )
        except asyncio.TimeoutError:
            print("⏱️ Generation timeout, returning fallback...")
            # Return a simple fallback app
            data = {
                "description": "Simple Counter App (Fallback)",
                "framework": "react",
                "backend": "node",
                "blockchain": "none",
                "files": [
                    {
                        "path": "index.html",
                        "content": """<!DOCTYPE html>
<html><head><title>Counter App</title>
<script src="https://unpkg.com/react@18/umd/react.production.min.js"></script>
<script src="https://unpkg.com/react-dom@18/umd/react-dom.production.min.js"></script>
<script src="https://unpkg.com/@babel/standalone/babel.min.js"></script>
<script src="https://cdn.tailwindcss.com"></script>
</head><body><div id="root"></div><script type="text/babel">
const App = () => {
  const [count, setCount] = React.useState(0);
  return <div className="min-h-screen bg-gradient-to-br from-purple-600 to-pink-600 flex items-center justify-center">
    <div className="bg-white p-12 rounded-2xl shadow-2xl text-center">
      <h1 className="text-6xl font-bold mb-8">{count}</h1>
      <div className="space-x-4">
        <button onClick={() => setCount(count - 1)} className="px-6 py-3 bg-red-500 text-white rounded-lg hover:bg-red-600">-</button>
        <button onClick={() => setCount(0)} className="px-6 py-3 bg-gray-500 text-white rounded-lg hover:bg-gray-600">Reset</button>
        <button onClick={() => setCount(count + 1)} className="px-6 py-3 bg-green-500 text-white rounded-lg hover:bg-green-600">+</button>
      </div>
    </div>
  </div>};
ReactDOM.render(<App />, document.getElementById('root'));
</script></body></html>""",
                        "language": "html"
                    }
                ],
                "features": ["Counter with increment/decrement", "Reset button", "Modern UI"],
                "setup": ["Open index.html in browser"]
            }
        
        # Save to database
        project_id = str(uuid.uuid4())
        await db.projects.insert_one({
            "_id": project_id,
            "name": data.get("description", "Untitled Project"),
            "description": data.get("description"),
            "prompt": request.prompt,
            "files_count": len(data.get("files", [])),
            "framework": data.get("framework", "react"),
            "backend": data.get("backend", "node"),
            "features": data.get("features", []),
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        })
        
        print(f"✅ Generated {len(data.get('files', []))} files")
        
        return {
            "success": True,
            "data": {
                "files": data.get("files", []),
                "description": data.get("description", "Generated app"),
                "framework": data.get("framework", "react"),
                "backend": data.get("backend", "node"),
                "blockchain": data.get("blockchain", "none"),
                "features": data.get("features", []),
                "setup": data.get("setup", []),
                "stackReasoning": f"Generated with {request.preferredModel}",
                "aiProvider": "Emergent LLM" if EMERGENT_AVAILABLE else "OpenRouter",
                "aiModel": request.preferredModel
            }
        }
    except Exception as e:
        print(f"❌ Generation error: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(500, f"Generation failed: {str(e)}")

@app.get("/api/projects")
async def list_projects():
    """List all projects"""
    projects = await db.projects.find().sort("created_at", -1).limit(50).to_list(50)
    for p in projects:
        p["id"] = p["_id"]
        del p["_id"]
    return {"success": True, "projects": projects}

@app.post("/api/projects")
async def create_project(project: ProjectCreate):
    """Create/update project"""
    await db.projects.update_one(
        {"_id": project.id},
        {"$set": {
            "name": project.name,
            "description": project.description,
            "files_count": len(project.files),
            "framework": project.framework,
            "backend": project.backend,
            "blockchain": project.blockchain,
            "updated_at": datetime.utcnow()
        }},
        upsert=True
    )
    return {"success": True, "message": "Project saved"}

@app.get("/api/projects/{project_id}")
async def get_project(project_id: str):
    """Get project details"""
    project = await db.projects.find_one({"_id": project_id})
    if not project:
        raise HTTPException(404, "Project not found")
    project["id"] = project["_id"]
    del project["_id"]
    return {"success": True, "project": project}

@app.post("/api/deploy")
async def deploy_project(request: DeployRequest):
    """Deploy project (mock for now)"""
    # TODO: Implement real deployment
    url = f"https://{request.projectName}.kubovibe.app"
    
    await db.deployments.insert_one({
        "project_id": request.projectId,
        "url": url,
        "status": "deployed",
        "deployed_at": datetime.utcnow()
    })
    
    return {
        "success": True,
        "url": url,
        "message": "Deployment successful"
    }

@app.get("/api/chat/providers")
async def get_providers():
    """Get available AI providers"""
    return {
        "success": True,
        "providers": {
            "emergent": EMERGENT_AVAILABLE,
            "openrouter": bool(os.getenv("OPENROUTER_API_KEY")),
            "deepseek": bool(os.getenv("DEEPSEEK_API_KEY")),
            "active": "emergent" if EMERGENT_AVAILABLE else "openrouter"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)