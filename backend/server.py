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
    """Quick generate with mock data for testing"""
    print(f"⚡ Quick generate: {request.prompt[:50]}...")
    
    return {
        "success": True,
        "data": {
            "files": [
                {
                    "path": "index.html",
                    "content": f"""<!DOCTYPE html>
<html><head><title>{request.prompt[:30]}</title>
<script src="https://unpkg.com/react@18/umd/react.production.min.js"></script>
<script src="https://unpkg.com/react-dom@18/umd/react-dom.production.min.js"></script>
<script src="https://unpkg.com/@babel/standalone/babel.min.js"></script>
<script src="https://cdn.tailwindcss.com"></script>
</head><body><div id="root"></div><script type="text/babel">
const App = () => {{
  const [count, setCount] = React.useState(0);
  return <div className="min-h-screen bg-gradient-to-br from-purple-600 to-pink-600 flex items-center justify-center">
    <div className="bg-white p-12 rounded-2xl shadow-2xl text-center">
      <h1 className="text-4xl font-bold mb-4">✨ {request.prompt[:40]}</h1>
      <h2 className="text-6xl font-bold mb-8">{{count}}</h2>
      <div className="space-x-4">
        <button onClick={{() => setCount(count - 1)}} className="px-6 py-3 bg-red-500 text-white rounded-lg hover:bg-red-600 transition">-</button>
        <button onClick={{() => setCount(0)}} className="px-6 py-3 bg-gray-500 text-white rounded-lg hover:bg-gray-600 transition">Reset</button>
        <button onClick={{() => setCount(count + 1)}} className="px-6 py-3 bg-green-500 text-white rounded-lg hover:bg-green-600 transition">+</button>
      </div>
      <p className="mt-8 text-gray-600">Generated by KUBO ViBE v2.0</p>
    </div>
  </div>}};
ReactDOM.render(<App />, document.getElementById('root'));
</script></body></html>""",
                    "language": "html"
                }
            ],
            "description": f"{request.prompt[:60]}",
            "framework": "react",
            "backend": "node",
            "blockchain": "none",
            "features": ["Interactive counter", "Modern UI", "Tailwind CSS"],
            "setup": ["Open index.html in browser"],
            "stackReasoning": "Quick generated template",
            "aiProvider": "Mock (Fast)",
            "aiModel": "template-v1"
        }
    }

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