# AI Humanizer - Improve Clarity and Natural Communication

An advanced end-to-end AI text humanization application designed to improve the clarity and naturalness of your written communication.

## 🌟 Features

### Core Analysis
- **🧠 NLP Processing** - Advanced natural language processing using NLTK and TextBlob
- **🎯 Tone Detection** - Identifies formal, casual, or emotional tone in text
- **📊 Readability Score** - Calculates Flesch-Kincaid readability index (0-100)
- **🔍 AI Content Probability** - Estimates likelihood of AI-generated content (0-1)
- **🌍 Multi-language Support** - Detects and processes 50+ languages

### Text Humanization
- **Tone Selection** - Choose Professional, Friendly, or Romantic tone
- **Sentence Complexity Reduction** - Simplifies long and complex sentences
- **Grammar Correction** - Automatic grammar improvements
- **Word Replacement Logic** - Replaces robotic and generic phrases

### Advanced Features
- **🤖 AI Score Detector** - Calculates how robotic text sounds
- **Highlight Robotic Sentences** - Identifies sentences that sound AI-generated
- **Real-time Rewriting** - Instant text transformation
- **Chrome Extension** - Use humanizer directly in your browser
- **User History Dashboard** - Track and manage all your processing history

## 🛠️ Tech Stack

- **Backend**: Python Flask
- **Frontend**: HTML/CSS (Bootstrap), JavaScript
- **NLP**: NLTK, TextBlob, spaCy (optional)
- **AI Integration**: OpenAI API (optional)
- **Database**: SQLite
- **Browser Extension**: Chrome/Chromium based

## 📋 Prerequisites

- Python 3.8+
- pip (Python package manager)
- Chrome/Chromium browser (for extension)
- OpenAI API key (optional, for advanced features)

## 🚀 Installation

### 1. Clone or Setup Project
```bash
cd c:\Users\DELL\OneDrive\Desktop\new
```

### 2. Create Virtual Environment (Recommended)
```bash
python -m venv venv
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Download NLTK Data
```bash
python -m nltk.downloader punkt stopwords
```

### 5. Configuration (Optional)
Create a `.env` file in the project root:
```
FLASK_ENV=development
OPENAI_API_KEY=your_openai_api_key_here
DATABASE_URL=sqlite:///humanizer.db
SECRET_KEY=your-secret-key-here
```

## 🏃 Running the Application

### Start the Flask Server
```bash
python run.py
```

The application will start at `http://localhost:5000`

### Install Chrome Extension (Optional)
1. Open Chrome and go to `chrome://extensions/`
2. Enable "Developer mode" (top right)
3. Click "Load unpacked"
4. Select the `chrome_extension` folder
5. The extension will appear in your extensions list

## 📖 Usage

### Web Interface
1. **Paste or type** your text in the input area
2. **Click "Analyze Text"** to get insights:
   - Tone detection with confidence scores
   - Readability score
   - AI content probability
   - Robotic sentence detection
3. **Select preferred tone**: Professional, Friendly, or Romantic
4. **Click "Humanize Text"** to transform your content
5. **View improvements** and copy the result

### Chrome Extension
1. Select any text on a webpage
2. Click the AI Humanizer icon in your toolbar
3. Choose your preferred tone
4. Click "Humanize" or "Analyze"
5. Copy the result with one click

## 🔌 API Endpoints

### Analysis
- `POST /api/analyze` - Analyze text for tone, readability, and AI content

### Humanization
- `POST /api/humanize` - Transform text with tone selection

### History Management
- `GET /api/history` - Retrieve user's processing history
- `POST /api/save-history` - Save text transformation to history
- `POST /api/clear-history` - Clear all user history

### Text Features
- `POST /api/highlight-robotic` - Identify robotic sentences
- `POST /api/real-time-rewrite` - Real-time text transformation

## 📊 How It Works

### Tone Detection Algorithm
- Analyzes vocabulary and phrase patterns
- Considers sentiment polarity and subjectivity
- Classifies into: Formal, Casual, or Emotional

### Readability Scoring
- Uses Flesch-Kincaid Grade Level formula
- Converts to 0-100 scale for easy interpretation
- Considers sentence length and syllable count

### AI Content Detection
- Detects generic phrases and patterns
- Analyzes emotional expression levels
- Identifies structured, robotic formatting
- Calculates overall AI probability score

### Humanization Process
1. Detects current tone and style
2. Applies tone-specific transformations
3. Reduces sentence complexity
4. Corrects grammar issues
5. Replaces robotic phrases with natural alternatives

## 🎨 Customization

### Modify Tone Profiles
Edit `app/text_humanizer.py` - `_apply_tone()` method to customize tone transformations

### Adjust Readability Formula
Edit `app/nlp_processor.py` - `calculate_readability_score()` method

### Add New Languages
Update language detection in `app/nlp_processor.py` - `detect_language()` method

## 🔐 Ethical Positioning

**Important**: This tool is designed to:
- **Improve clarity and natural communication**
- **Enhance readability and engagement**
- **Help non-native speakers communicate better**
- **Make professional writing more accessible**

This is **NOT** marketed as a tool to bypass AI detection or deceive readers. Focus is on genuine communication improvement.

## 📝 Database Schema

### Users Table
- `id` - Primary key
- `username` - Unique username
- `email` - User email
- `created_at` - Account creation timestamp

### TextHistory Table
- `id` - Primary key
- `user_id` - Foreign key to Users
- `original_text` - Original input text
- `humanized_text` - Transformed output
- `tone_selected` - Applied tone
- `ai_score` - AI content probability
- `readability_score` - Readability assessment
- `language` - Detected language
- `created_at` - Processing timestamp

## 🐛 Troubleshooting

### NLTK Data Missing
```bash
python -m nltk.downloader punkt stopwords
```

### OpenAI API Errors
- Verify API key in `.env` file
- Check API rate limits
- Ensure sufficient API credits

### Chrome Extension Not Working
- Verify Flask server is running on `localhost:5000`
- Check browser console for CORS issues
- Reload extension after changes

## 🚀 Advanced Deployment

### Run with Gunicorn
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 run:app
```

### Docker Deployment
```bash
docker build -t ai-humanizer .
docker run -p 5000:5000 ai-humanizer
```

## 📚 Dependencies

- **Flask** - Web framework
- **NLTK** - Natural Language Toolkit
- **TextBlob** - Text processing
- **transformers** - Hugging Face transformers
- **OpenAI** - GPT API integration
- **langdetect** - Language detection
- **SQLAlchemy** - ORM database

## 🤝 Contributing

Contributions are welcome! Areas for improvement:
- Additional language support
- More tone options
- ML-based tone detection
- Real-time collaborative editing
- Mobile app version

## 📄 License

This project is available for personal and commercial use.

## ❓ FAQ

**Q: Does this bypass AI detection?**
A: No. This tool improves clarity and naturalness of communication. It's designed to make any text, including AI-generated content, clearer and more readable.

**Q: Is my data saved?**
A: Yes, all transformations are saved in local SQLite database for history tracking. No data is sent to external servers.

**Q: Can I use it without OpenAI API?**
A: Yes! The app works perfectly with built-in NLP processing. OpenAI API is optional for advanced features.

**Q: Does it work offline?**
A: The Flask server needs to run locally. All processing is done on your machine except when using optional OpenAI API.

## 📞 Support

For issues or questions:
1. Check the FAQ section above
2. Review the troubleshooting section
3. Check console logs for error messages
4. Verify all dependencies are installed

---

**Happy Humanizing! 🎉**

*Transform your text. Improve your communication.*
