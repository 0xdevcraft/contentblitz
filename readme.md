# ContentBlitz 🚀

**Intelligent Multi-Agent Content Marketing System**

ContentBlitz is an AI-powered content creation platform that automates research, writing, and optimization to deliver timely, tailored, platform-ready content at scale.

## 🌟 Features

### Core Agents
- **Research Agent**: Market analysis, competitor insights, trend identification
- **Blog Writing Agent**: SEO-optimized long-form content (1500-2500 words)
- **LinkedIn Agent**: Platform-optimized social media posts with variations
- **Image Generation Agent**: Custom visuals using DALL-E 3

### Advanced Capabilities
- ✅ Intelligent query routing with GPT-4
- ✅ Multi-turn conversation memory
- ✅ Brand voice consistency across all content
- ✅ ChromaDB vector storage for semantic search
- ✅ SEO analysis and optimization
- ✅ Content performance scoring
- ✅ Export to multiple formats (JSON, Markdown, PDF)

## 📁 Project Structure

```
ContentBlitz/
├── main.py                      # FastAPI server
├── agents/
│   ├── orchestrator.py          # Query routing & coordination
│   ├── research_agent.py        # Market research
│   ├── blog_agent.py            # Blog content generation
│   ├── linkedin_agent.py        # Social media posts
│   └── image_agent.py           # Visual content
├── memory/
│   ├── vector_store.py          # ChromaDB integration
│   └── conversation.py          # Conversation history
├── brand/
│   └── voice_manager.py         # Brand voice consistency
├── utils/
│   └── seo_analyzer.py          # SEO optimization
├── config/
│   └── settings.py              # Configuration
├── requirements.txt             # Python dependencies
└── .env                         # Environment variables
```

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- OpenAI API key
- (Optional) SERP API key for web search

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/contentblitz.git
cd contentblitz
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**
```bash
cp .env.example .env
# Edit .env and add your API keys
```

5. **Run the server**
```bash
python main.py
```

The API will be available at `http://localhost:8000`

## 📚 API Documentation

### Generate Content
```bash
POST /api/generate
```

**Request Body:**
```json
{
  "query": "Write a blog about AI content marketing",
  "conversation_id": "optional_id",
  "brand_voice": {
    "tone": "professional",
    "industry": "technology",
    "target_audience": "B2B decision makers"
  },
  "include_seo": true,
  "include_images": false
}
```

**Response:**
```json
{
  "agent": "blog",
  "content_type": "blog_article",
  "content": {
    "title": "...",
    "body": "...",
    "seo_keywords": [...],
    "readability_score": 75
  },
  "metadata": {
    "timestamp": "2024-01-15T10:30:00",
    "seo_optimized": true
  },
  "conversation_id": "conv_123456"
}
```

### Other Endpoints

- `GET /api/conversation/{conversation_id}` - Retrieve conversation history
- `POST /api/brand-voice` - Set brand voice settings
- `GET /api/brand-voice` - Get current brand voice
- `POST /api/train-brand-voice` - Train from examples
- `GET /api/search-content?query=keyword` - Search content library
- `POST /api/analyze-seo` - Analyze content SEO score
- `GET /api/stats` - System statistics

## 🎯 Usage Examples

### 1. Research Agent
```python
import requests

response = requests.post('http://localhost:8000/api/generate', json={
    "query": "Research AI content marketing trends 2024",
    "include_seo": True
})

print(response.json())
```

**Output:**
- Market analysis
- Key findings
- Competitor insights
- Opportunities
- Relevant keywords

### 2. Blog Agent
```python
response = requests.post('http://localhost:8000/api/generate', json={
    "query": "Write a comprehensive guide about content automation",
    "brand_voice": {
        "tone": "authoritative",
        "industry": "marketing technology"
    }
})
```

**Output:**
- SEO-optimized title
- Meta description
- Full article (1500-2500 words)
- Reading time
- Keyword analysis

### 3. LinkedIn Agent
```python
response = requests.post('http://localhost:8000/api/generate', json={
    "query": "Create LinkedIn post about marketing efficiency"
})
```

**Output:**
- Main post
- 3 style variations (storytelling, educational, thought leadership)
- Hashtags
- Best posting times
- Engagement tips

### 4. Image Agent
```python
response = requests.post('http://localhost:8000/api/generate', json={
    "query": "Generate image for digital transformation blog post"
})
```

**Output:**
- Generated image URL
- Optimized prompt
- Style guide
- Usage recommendations
- Design notes

## 🎨 Brand Voice Training

Train the system with your existing content:

```python
response = requests.post('http://localhost:8000/api/train-brand-voice', json={
    "examples": [
        "Your blog post 1...",
        "Your blog post 2...",
        "Your social media post..."
    ]
})
```

The system will:
1. Analyze writing patterns
2. Extract tone and style
3. Identify key phrases
4. Create brand voice profile
5. Apply consistently to all future content

## 🔧 Configuration

### Environment Variables

```bash
# OpenAI Configuration
OPENAI_API_KEY=sk-...
DEFAULT_MODEL=gpt-4-turbo-preview
EMBEDDING_MODEL=text-embedding-3-small
IMAGE_MODEL=dall-e-3

# Web Search (Optional)
SERP_API_KEY=your_serp_api_key

# Server Settings
HOST=0.0.0.0
PORT=8000
DEBUG=True

# Database
CHROMADB_PATH=./chromadb_data
MAX_CONVERSATION_HISTORY=50

# Features
ENABLE_IMAGE_GENERATION=True
ENABLE_RESEARCH_AGENT=True
ENABLE_SEO_ANALYSIS=True
```

## 📊 SEO Analysis

The SEO analyzer provides:

- **Keyword Analysis**: Density, placement, optimization
- **Readability Score**: Flesch Reading Ease
- **Structure Analysis**: Headings, lists, links
- **Overall Score**: 0-100 with letter grade
- **Recommendations**: Actionable improvements

Example:
```python
response = requests.post('http://localhost:8000/api/analyze-seo', json={
    "content": "Your article content...",
    "target_keywords": ["content marketing", "AI tools"]
})
```

## 🔍 Vector Search

Search previously generated content:

```python
response = requests.get('http://localhost:8000/api/search-content', params={
    "query": "AI marketing strategies",
    "limit": 5
})
```

Returns semantically similar content from your library.

## 🚢 Deployment

### Docker (Recommended)

```dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

```bash
docker build -t contentblitz .
docker run -p 8000:8000 --env-file .env contentblitz
```

### Production Considerations

1. **Use environment-specific configs**
2. **Set up proper logging**
3. **Enable API authentication**
4. **Use PostgreSQL for conversation storage**
5. **Add Redis for caching**
6. **Configure CORS properly**
7. **Set up monitoring (Prometheus + Grafana)**
8. **Use nginx as reverse proxy**

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=. --cov-report=html

# Run specific test file
pytest tests/test_blog_agent.py
```

## 📈 Performance Optimization

1. **Caching**: Use Redis for frequent queries
2. **Batch Processing**: Generate multiple pieces simultaneously
3. **Async Operations**: All agents use async/await
4. **Vector DB**: ChromaDB for fast semantic search
5. **Model Selection**: Use GPT-3.5-turbo for speed, GPT-4 for quality

## 🛠️ Extending ContentBlitz

### Adding a New Agent

1. Create agent file in `agents/` directory
2. Implement `generate()` method
3. Register in orchestrator
4. Update routing logic

Example:
```python
class TwitterAgent:
    async def generate(self, query: str, context: list):
        # Your implementation
        return {
            "tweet": "...",
            "hashtags": [...]
        }
```

### Custom Content Types

Add new content types by extending the base agent pattern and updating the vector store collections.

## 📝 Roadmap

- [ ] Multi-language support
- [ ] CMS integrations (WordPress, Contentful)
- [ ] Real-time collaboration
- [ ] A/B testing framework
- [ ] Performance analytics dashboard
- [ ] Email campaign generator
- [ ] Video script agent
- [ ] Podcast outline agent

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details

## 🆘 Support

- **Documentation**: [docs.contentblitz.ai](https://docs.contentblitz.ai)
- **Issues**: [GitHub Issues](https://github.com/yourusername/contentblitz/issues)
- **Discord**: [Join our community](https://discord.gg/contentblitz)

## 🙏 Acknowledgments

- OpenAI for GPT-4 and DALL-E 3
- ChromaDB for vector database
- FastAPI framework
- All contributors

---

**Built with ❤️ by the ContentBlitz Team**

For more information, visit [contentblitz.ai](https://contentblitz.ai)
