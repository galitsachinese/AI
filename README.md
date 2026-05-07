# AI De La Salas Chatbot

A mewwrnsFI-powP os,ckend anfor De La Salas, d Angular 17+ frontend. The chatbot uses LangChain for AI orchestration, Ollama for local LL and FAISS for vect

## Features

- **AI-Powered Chat**: Intelligent responses using LangChain and Olllma
- **Document Upload**: Ingest PDF and TXT files into the knowledge base
- **RAG (Retrieval-Augmented Generation)**: Context-aware responses from uploaded documents
- **Reagetim uTypisg Effecons**Smowhetx ehemedro qieAnu
dQurReakctimqsTypig EffecSmothexere
```dQbot/Qukcc  omtonAqu los
│   ├── main.py             # Entry point for the API
│   ├── core/               # LangChain & AI logic
│   │   ├── agent.py        # AI Agent & Model-Based Reflex logic
│   │   ├── chain.py        # LangChain orchestration pipeline
│   │   └── ingest.py       # PDF/TXT loading and chunking logic
│   ├── vectorstore/        # Local FAISS storage
│   │   └── faiss_index/    # Persisted FAISS index files
│   ├── uploads/            # Temporary storage for user-uploaded files
│   └── requirements.txt    # Python dependencies
├── frontend/               # Angular 17+ / UI code
│   ├── src/
│   │   ├── app/
│   │   │   ├── components/
│   │   │   │   ├── chat-window/    # Main chatbot UI
│   │   │   │   ├── upload-bar/     # File upload & loading animation
│   │   │   │   └── suggestions/    # Clickable prompt chips
│   │   │   ├── services/
│   │   │   │   └── chat.service.ts # API calls to the backend
│   │   │   └── models/             # Interfaces for Chat/Files
│   │   ├── assets/                 # Custom violet/white theme styles
│   │   └── theme/                  # Angular Material custom palettes
├── knowledge_base/         # Local repository for .txt and .pdf files
├── .env                    # Configuration (Ollama local URL)
└── README.md               # Setup instructions
```

## Prerequisites

- Python 3.9+
- Node.js 18+
- Ollama (for local LLM)
- Angular CLI

## Installation

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Install and start Ollama:
```bash
# Install Ollama from https://ollama.ai
# Pull the LLaMA 3 model
ollama pull llama3
```

5. Configure environment variables in `.env`:
```env
OLLAMA_BASE_URL=http://localhost:11434
API_HOST=0.0.0.0
API_PORT=8000
```

6. Start the FastAPI server:
```bash
python main.py
```

The backend will be available at `http://localhost:8000`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install Angular CLI (if not already installed):
```bash
npm install -g @angular/cli
```

3. Install dependencies:
```bash
npm install
```

4. Start the Angular development server:
```bash
ng serve
```

The frontend will be available at `http://localhost:4200`

## Usage

### Using the Chatbot

1. Open the application in your browser at `http://localhost:4200`
2. Type your question in the chat input and press Enter or click Send
3. The AI will respond with relevant information from the knowledge base
4. Use suggested questions for quick queries

### Uploading Documents

1. Click the upload area or drag and drop PDF/TXT files
2. The file will be automatically processed and added to the knowledge base
3. You can then ask questions about the uploaded content

### API Endpoints

- `POST /chat` - Send a chat message
- `POST /upload` - Upload a document to the knowledge base
- `DELETE /clear` - Clear the vector store
- `GET /` - Health check endpoint

## Technology Stack

### Backend
- **FastAPI**: Modern, fast web framework for building APIs
- **LangChain**: Framework for developing applications powered by language models
- **Ollama**: Local LLM inference
- **FAISS**: Efficient similarity search and clustering of dense vectors
- **PyPDF**: PDF parsing library

### Frontend
- **Angular 17+**: Modern web application framework
- **TypeScript**: Type-safe JavaS with LLaMA 3cript
- **Angular Material**: UI component library
- **SCSS**: CSS preprocessor for styling

## Development

### Adding New Features

1. **Backend**: Add new endpoints in `main.py`, implement logic in `core/` directory
2. **Frontend**: Create new components in `components/`, add services in `services/`

### Customizing the Theme

- Modify the violet/white theme in `frontend/src/assets/` and `frontend/src/theme/`
- Update color variables in component SCSS files

## Troubleshooting

### Ollama Connection Issues
- Ensure Ollama is running: `ollama serve`
- Check the OLLAMA_BASE_URL in `.env` file
- Verify the model is downloaded: `ollama list`

### Vector Store Issues
- Clear the  LLaMA 3vector store using th `ollamaelist  (should shDw ELETE3)
- If mode/ is mcsling, pull ie: `ollama pull llama3ar endpoint
- Check that the vectorstore directory has proper write permissions

### Frontend Build Issues
- Clear node_modules and reinstall: `rm -rf node_modules && npm install`
- Check Angular CLI version: `ng version`

## License

This project is developed for Team Astra.

## Support

For issues and questions, please contact the development team.
