# 🎨 ContentBlitz Web UI

## Access the UI

1. **Make sure you have your OpenAI API key set up:**
   ```bash
   cp .env.example .env
   # Edit .env and add: OPENAI_API_KEY=sk-your-key-here
   ```

2. **Start the server:**
   ```bash
   python main.py
   ```

3. **Open the UI in your browser:**
   ```
   http://localhost:8000/ui
   ```

## Features

### 🤖 **Smart Agent Selection**
- **Auto-Route**: Let the AI decide which agent to use
- **Blog**: Generate SEO-optimized blog posts (1500-2500 words)
- **LinkedIn**: Create engaging social media posts with variations
- **Research**: Conduct market research and competitor analysis
- **Image**: Generate custom visuals with DALL-E 3

### 🎨 **Customization Options**
- Choose brand tone (Professional, Casual, Authoritative, etc.)
- Toggle SEO analysis on/off
- See real-time API connection status

### 📊 **Rich Content Display**
- Word count and reading time for blogs
- SEO scores and keyword analysis
- Multiple style variations for LinkedIn posts
- Image previews for generated visuals
- Formatted research reports

### ⚡ **Quick Examples**
One-click examples to get started quickly:
- Blog: AI Marketing Trends
- LinkedIn: Productivity Tips
- Research: Content Marketing Analysis
- Image: Tech Blog Header

## UI Preview

The interface includes:
- Clean, modern design with gradient background
- Card-based layout for easy navigation
- Real-time loading indicators
- Color-coded agent badges
- Keyword tags and statistics
- Mobile-responsive design

## Alternative Access Methods

### 1. **Interactive API Docs (Swagger UI)**
```
http://localhost:8000/docs
```

### 2. **ReDoc Documentation**
```
http://localhost:8000/redoc
```

### 3. **Direct API Calls**
```bash
curl -X POST http://localhost:8000/api/generate \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Write a blog about AI",
    "include_seo": true
  }'
```

### 4. **Python Client**
```python
import requests

response = requests.post('http://localhost:8000/api/generate', json={
    "query": "Write a blog about AI content marketing",
    "brand_voice": {
        "tone": "professional",
        "industry": "technology"
    },
    "include_seo": True
})

print(response.json())
```

## Troubleshooting

### UI not loading?
- Make sure server is running: `python main.py`
- Check the terminal for any errors
- Verify port 8000 is not in use

### API connection failed?
- Ensure your `.env` file has a valid `OPENAI_API_KEY`
- Check that all dependencies are installed
- Look for error messages in the browser console (F12)

### Content generation fails?
- Verify your OpenAI API key is valid and has credits
- Check the terminal output for error messages
- Try a simpler query first to test connectivity

## Screenshots

The UI features:
- 🎯 Agent selection buttons with emojis
- 📝 Large text area for queries
- ⚙️ Configuration options (tone, SEO)
- 📊 Stats display (word count, reading time, SEO score)
- 🏷️ Keyword tags
- 🎨 Clean, professional design

Enjoy creating content with ContentBlitz! 🚀
