# 🚀 KUBO ViBE v2.0 - GUIA COMPLETO DE USO

## ✅ PROBLEMA RESOLVIDO

**O loop infinito foi corrigido!** O problema era cache do webpack. Após limpar o cache e reiniciar, tudo funciona perfeitamente.

---

## 📖 Como Usar a Plataforma

### 1️⃣ Acessar a Homepage
🌐 **URL**: https://kai-power-app.preview.emergentagent.com/

Você verá:
- Hero section com título "Build Production Apps in Minutes, Not Months"
- Estatísticas (10K+ apps, 99.9% uptime, <2min deploy)
- 6 feature cards com animações
- Botão "Start Building" no topo direito

### 2️⃣ Entrar no Builder (AI Generator)
👉 Clique em **"Start Building"** ou **"Dashboard"** no header

Ou acesse direto: https://kai-power-app.preview.emergentagent.com/builder

---

## 🎨 Usando o Builder

### Opção A: Templates Rápidos (Recomendado)

Na seção **"QUICK START TEMPLATES"**, você verá 6 cards:

1. **✅ Todo App** - Task management app
2. **🔢 Counter App** - Simple counter
3. **🧮 Calculator** - Basic calculator
4. **🌤️ Weather App** - Weather dashboard
5. **⏱️ Pomodoro Timer** - Focus timer
6. **📝 Notes App** - Note taking

**Como usar:**
1. Clique em qualquer template
2. O prompt será preenchido automaticamente
3. Clique em **"Generate App"**
4. Aguarde 10-30 segundos enquanto a IA gera o código
5. Veja o resultado!

### Opção B: Prompt Customizado

1. Escreva sua própria descrição no textarea "DESCRIBE YOUR APPLICATION"
   
   **Exemplos de prompts:**
   ```
   - "Create a todo app with dark mode and priority levels"
   - "Build a calculator with scientific functions"
   - "Make a weather dashboard with 7-day forecast"
   - "Create a music player with playlist management"
   - "Build an e-commerce product catalog with cart"
   ```

2. (Opcional) Clique no ⚙️ **Settings** para incluir features:
   - 🔐 Authentication JWT
   - 💰 Bank4App (PIX)
   - 📦 Upload IPFS
   - 💎 Web3 (wagmi)

3. Clique em **"Generate App"**

---

## 📊 Após a Geração

Quando a IA terminar, você verá 3 áreas:

### 1. File Tree (Esquerda)
- Lista hierárquica de todos os arquivos gerados
- Clique em qualquer arquivo para visualizar o código

### 2. Main Content (Centro/Direita)
Duas abas:

#### Tab 1: **Live Preview**
- Renderização real do app em iframe
- Você pode interagir com a aplicação
- Botões de refresh e open external

#### Tab 2: **Code Editor**
- Visualização do código com syntax highlighting
- Coloração por linguagem (JS, CSS, HTML)
- Line numbers e scroll

### 3. Actions (Topo Direito)
- **💾 Save** - Salva projeto no MongoDB
- **📦 Export** - Baixa JSON com todos os arquivos
- **⬅️ Back** - Volta para homepage

---

## 🎯 Templates Disponíveis (12 Total)

Além dos 6 visíveis, há mais templates disponíveis:

7. **❓ Quiz App** - Interactive quiz with score
8. **💰 Expense Tracker** - Finance management
9. **🎵 Music Player** - Audio player UI
10. **💬 Chat Interface** - Messaging app
11. **🛒 E-commerce** - Product catalog
12. **📊 Analytics Dashboard** - Data visualization

---

## 🔧 Funcionalidades Técnicas

### IA Integration
- **Emergent LLM** (Primário): GPT-5.2, Claude Sonnet 4.5, Gemini 3 Pro
- **OpenRouter** (Fallback): Múltiplos modelos
- **DeepSeek** (Alternativa): Modelo econômico

### Código Gerado
- ✅ **React 18** com CDN
- ✅ **Babel Standalone** para JSX
- ✅ **Tailwind CSS** via CDN
- ✅ **Event handlers** funcionais
- ✅ **State management** com useState
- ✅ **Styled components** com gradientes
- ✅ **Responsive design**

### Arquivos Típicos Gerados
```
index.html      - HTML completo com CDN links
App.js          - Componente React principal
styles.css      - CSS customizado + Tailwind
components/     - Componentes adicionais (se necessário)
README.md       - Documentação (opcional)
package.json    - Dependências (opcional)
```

---

## 📱 Acessar Dashboard

🌐 **URL**: https://kai-power-app.preview.emergentagent.com/dashboard

Você verá:
- Lista de todos os projetos gerados
- Cards com informações (nome, data, framework)
- Botões: **Open** (reabrir projeto) e **Delete**
- **+ New Project** para criar novo

---

## 🐛 Troubleshooting

### "Stuck on loading" (Loop infinito)
✅ **RESOLVIDO** - Cache foi limpo. Se acontecer novamente:
```bash
# No terminal do servidor
cd /app/frontend
rm -rf node_modules/.cache
sudo supervisorctl restart frontend
```

### "Generation failed"
- Aguarde alguns segundos e tente novamente
- Sistema tem fallback automático entre IAs
- Verifique logs: `tail -f /var/log/supervisor/backend.out.log`

### "App preview não funciona"
- Alguns apps complexos podem precisar de servidor local
- Use a tab "Code Editor" para copiar o código
- Cole em seu editor local e execute com `npm start`

---

## 🎨 Design Features

### Dark Mode Enterprise
- Background: `#0B0B0F` (Deep Obsidian)
- Brand: `#7C3AED` (Electric Violet)
- Gradientes: Purple → Magenta
- Glassmorphism com backdrop-blur

### Animações
- Framer Motion para transições
- Hover effects nos cards
- Loading spinners
- Toast notifications

### Tipografia
- **Headings**: Manrope (500-700)
- **Body**: Manrope (400-500)
- **Code**: JetBrains Mono

---

## 🚀 Próximas Features

1. **Monaco Editor** - Edit código direto no browser
2. **Real Deploy** - Deploy automático para Vercel/Netlify
3. **Version Control** - Histórico de versões
4. **Templates Expansion** - Mais 24 templates
5. **Collaboration** - Trabalho em equipe
6. **AI Chat** - Conversar com IA para iterar
7. **Export Variants** - Export para GitHub, CodeSandbox

---

## 📞 Support

Se encontrar problemas:
1. Verifique logs: `/var/log/supervisor/`
2. Restart services: `sudo supervisorctl restart frontend backend`
3. Clear cache: `rm -rf /app/frontend/node_modules/.cache`

---

## ✨ Dicas Pro

1. **Seja específico** nos prompts
   - ❌ "Create a todo app"
   - ✅ "Create a todo app with dark mode, priority levels (high/medium/low), due dates, and filter by status"

2. **Use templates como base** e customize o prompt

3. **Explore o código gerado** na tab Code Editor para aprender

4. **Teste o preview** clicando em botões e inputs

5. **Export e modifique** localmente para projects maiores

---

**🎉 KUBO ViBE v2.0 está 100% funcional e pronto para usar!**

💜 **Desenvolvido com Emergent AI**
