# 🌊 GuideWell AI

**Guiding communities with groundwater intelligence**

GuideWell AI is a free, local-first AI platform that helps people understand groundwater status, availability, and sustainability using AI chat and real data.

![GuideWell AI](./frontend/public/logo.png)

---

## 🎯 Target Users

- **Local Communities** - Understand water safety in your area
- **Students** - Learn about groundwater science
- **Farmers** - Make informed decisions about irrigation
- **Researchers** - Access structured groundwater data
- **Policymakers** - Data-driven water resource planning

---

## ✨ Features

### 🗺️ Location-Based Insights
- Auto-detect user location via GPS
- District-level groundwater data
- Color-coded status indicators:
  - 🟢 **Green** = Safe
  - 🟡 **Yellow** = Semi-Critical
  - 🔴 **Red** = Over-Exploited

### 📊 Data Visualization
- Groundwater depth display
- Trend indicators (increasing/decreasing)
- Year-wise historical charts
- pH and water quality metrics

### 🤖 AI Chatbot (RAG-Powered)
- Ask questions like:
  - "Is groundwater safe in my area?"
  - "Can I dig a borewell here?"
  - "Why has water level reduced?"
  - "What can we do to improve groundwater?"
- Simple, human-friendly responses
- Actionable suggestions

---

## 🏗️ Architecture

```
guidewell-ai/
├── frontend/           # React + Vite frontend
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   └── styles/
│   └── public/
├── backend/            # FastAPI backend
│   ├── app/
│   │   ├── routes/
│   │   ├── services/
│   │   ├── models/
│   │   └── utils/
│   ├── data/           # CSV/JSON datasets
│   └── vectordb/       # ChromaDB vector store
└── README.md
```

---

## 🚀 Quick Start

### Prerequisites
- Node.js 18+
- Python 3.10+
- Git

### 1. Clone & Setup

```bash
# Navigate to project
cd guidewell-ai

# Install frontend dependencies
cd frontend
npm install

# Install backend dependencies
cd ../backend
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

### 2. Start the Backend

```bash
cd backend
venv\Scripts\activate
python -m uvicorn app.main:app --reload --port 8000
```

### 3. Start the Frontend

```bash
cd frontend
npm run dev
```

### 4. Open in Browser

Visit `http://localhost:5173`

---

## 🔧 Configuration

### Environment Variables

Create `.env` files in both `frontend` and `backend` directories:

**backend/.env**
```env
# LLM Configuration (choose one)
GEMINI_API_KEY=your_gemini_api_key  # Optional: for Gemini
OLLAMA_BASE_URL=http://localhost:11434  # Optional: for local Ollama

# Vector Database
CHROMA_PERSIST_DIR=./vectordb
```

**frontend/.env**
```env
VITE_API_URL=http://localhost:8000
```

---

## 🤖 AI Chatbot Setup

The chatbot uses RAG (Retrieval-Augmented Generation) with:

1. **Embeddings**: HuggingFace `all-MiniLM-L6-v2`
2. **Vector Store**: ChromaDB
3. **LLM Options**:
   - Google Gemini (API)
   - Ollama (local, recommended: Mistral/LLaMA)
   - LlamaCpp (local GGUF models)

### Using Local LLM (Ollama)

```bash
# Install Ollama
winget install Ollama.Ollama

# Pull a model
ollama pull mistral

# Run Ollama server
ollama serve
```

---

## 📊 Data Sources

The platform uses groundwater data from:
- Central Ground Water Board (CGWB)
- Tamil Nadu State Water Resources
- Local sensor data (when available)

### Data Schema

```csv
State,District,Location,Year,WaterLevel_mbgl,pH,Quality,Scenario
Tamil Nadu,Coimbatore,Sulur - Kalapatti,2023,9.8,7.30,Good,Safe
```

---

## 🎨 UI/UX Design

- **Theme**: Modern glassmorphism with water-inspired gradients
- **Colors**: Teal, cyan, and blue palette
- **Typography**: Inter font family
- **Animations**: Smooth transitions and micro-interactions

---

## 📝 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/groundwater` | GET | Get all groundwater data |
| `/api/groundwater/{district}` | GET | Get district-specific data |
| `/api/groundwater/location` | GET | Get data by lat/long |
| `/api/trends/{district}` | GET | Get historical trends |
| `/api/chat` | POST | AI chatbot response |

---

## 🔮 Future Roadmap

- [ ] Multilingual support (English + Tamil)
- [ ] IoT sensor integration
- [ ] PDF report generation
- [ ] Government API integration
- [ ] Mobile app (React Native)
- [ ] Offline-first PWA support

---

## 🏆 Built For

This project was built as a hackathon submission demonstrating:
- AI for public good
- Local-first architecture
- Clean, modular code
- Production-ready design

---

## 📄 License

MIT License - Free for everyone!

---

## 🤝 Contributing

Contributions are welcome! Please read our contributing guidelines.

---

**Made with 💧 for communities everywhere**
