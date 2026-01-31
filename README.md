# 🦞 OpenClaw Starter Kit

**Your personal AI assistant. Any OS. Any Platform. The lobster way.**

<div align="center">

[![Join The Agentic Advantage](https://img.shields.io/badge/JOIN-The_Agentic_Advantage-blue?style=for-the-badge)](https://www.skool.com/ai-elite-9507/about?ref=67521860944147018da6145e3db6e51c)

*Want to build real projects? Join builders who ship.*

</div>

---

Inspired by the trending [openclaw/openclaw](https://github.com/openclaw/openclaw) repo, this starter kit gives you **actual working code** to build your own AI assistant from scratch. No fluff, no theory - just code that runs.

## 🚀 Quick Start

Get your AI assistant running in 3 steps:

```bash
# 1. Clone and navigate
git clone https://github.com/yourusername/openclaw-starter-kit.git
cd openclaw-starter-kit

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run your assistant
python src/main.py
```

That's it. Your AI assistant is now running locally.

## 💡 What You Get

This isn't just another chatbot. You get:

- ✅ **Cross-platform AI assistant** (Windows, macOS, Linux)
- ✅ **Modular architecture** for easy customization
- ✅ **Working examples** you can run immediately
- ✅ **Production-ready utilities** for real projects
- ✅ **Zero vendor lock-in** - runs anywhere Python runs

## 🔧 Quick Example

Here's your assistant in action:

```python
from src.main import OpenClawAssistant

# Initialize your assistant
assistant = OpenClawAssistant()

# Ask it anything
response = assistant.chat("What's the weather like today?")
print(response)

# Add custom skills
assistant.add_skill("file_manager", FileManagerSkill())
assistant.add_skill("web_search", WebSearchSkill())

# Your assistant just got smarter
```

## 📁 Project Structure

```
openclaw-starter-kit/
├── src/
│   ├── __init__.py      # Package initialization
│   ├── main.py          # Core assistant logic
│   └── utils.py         # Helper functions and utilities
├── examples/
│   └── quickstart.py    # Get started in 5 minutes
└── requirements.txt     # All dependencies
```

### File Breakdown

**`src/main.py`** - The heart of your assistant. Contains the `OpenClawAssistant` class with conversation handling, skill management, and core AI logic.

**`src/utils.py`** - Essential utilities like configuration management, logging setup, API helpers, and common functions you'll use everywhere.

**`examples/quickstart.py`** - Copy-paste examples to get started immediately. Shows basic usage, skill creation, and common patterns.

**`requirements.txt`** - All the packages you need. Minimal dependencies, maximum functionality.

## ⚙️ Configuration

Create a `.env` file in your project root:

```env
# Required
OPENAI_API_KEY=your_openai_api_key_here

# Optional
ASSISTANT_NAME=MyClaw
LOG_LEVEL=INFO
MAX_CONVERSATION_HISTORY=50

# Add your own
WEATHER_API_KEY=your_weather_key
SEARCH_API_KEY=your_search_key
```

### Environment Setup

```python
# src/utils.py handles this automatically
from src.utils import get_config

config = get_config()
api_key = config.get('OPENAI_API_KEY')
```

## 🎯 Real Examples

### Basic Chat Assistant

```python
from src.main import OpenClawAssistant

assistant = OpenClawAssistant()

while True:
    user_input = input("You: ")
    if user_input.lower() == 'quit':
        break
    
    response = assistant.chat(user_input)
    print(f"Assistant: {response}")
```

### Custom Skills

```python
from src.main import OpenClawAssistant
from src.utils import SkillBase

class WeatherSkill(SkillBase):
    def execute(self, location):
        # Your weather logic here
        return f"Weather in {location}: Sunny, 72°F"

assistant = OpenClawAssistant()
assistant.add_skill("weather", WeatherSkill())

# Now your assistant knows weather
response = assistant.chat("What's the weather in New York?")
```

### File Operations

```python
from src.utils import FileManager

fm = FileManager()

# Read files
content = fm.read_file("data.txt")

# Write files
fm.write_file("output.txt", "Hello from OpenClaw!")

# List directories
files = fm.list_files("./documents")
```

## 🛠️ Troubleshooting

### Common Issues

**"No module named 'openai'"**
```bash
pip install -r requirements.txt
```

**"API key not found"**
- Create `.env` file in project root
- Add `OPENAI_API_KEY=your_key_here`
- Restart your script

**"Permission denied" on Linux/macOS**
```bash
chmod +x src/main.py
python3 src/main.py
```

**Assistant responses are slow**
- Check your internet connection
- Verify API key is valid
- Consider using a different model in config

### Debug Mode

Enable detailed logging:

```python
from src.utils import setup_logging

setup_logging(level="DEBUG")
```

### Need Help?

1. Check the `examples/quickstart.py` file
2. Review error logs in `logs/openclaw.log`
3. Verify all environment variables are set
4. Test with minimal example first

## 🎨 Customization

### Add Your Own Skills

```python
class MyCustomSkill(SkillBase):
    def __init__(self):
        super().__init__()
        self.name = "my_skill"
        self.description = "Does something amazing"
    
    def execute(self, *args, **kwargs):
        # Your logic here
        return "Custom skill executed!"

assistant.add_skill("custom", MyCustomSkill())
```

### Modify Personality

```python
assistant = OpenClawAssistant(
    personality="You are a helpful coding assistant",
    temperature=0.7,
    max_tokens=150
)
```

## 📦 Dependencies

Core packages (see `requirements.txt`):
- `openai` - AI model integration
- `python-dotenv` - Environment management
- `requests` - HTTP requests
- `colorama` - Cross-platform colored output

All dependencies are pinned for stability.

## 🔄 Next Steps

1. **Run the quickstart**: `python examples/quickstart.py`
2. **Add your API key** to `.env`
3. **Create your first custom skill**
4. **Build something amazing**

This starter kit gives you the foundation. The rest is up to your creativity.

---

<div align="center">

## Ready to Build Something Real?

This starter kit gets you started, but **shipping requires more than code**.

**[The Agentic Advantage](https://www.skool.com/ai-elite-9507/about?ref=67521860944147018da6145e3db6e51c)** is where serious builders:

- Get **weekly implementation guides** (not theory)
- Access **proven templates** that actually work
- Connect with **builders who ship**, not talkers
- Learn the **money-making patterns** others miss

[![Join Now](https://img.shields.io/badge/JOIN-The%20Agentic%20Advantage-green?style=for-the-badge)](https://www.skool.com/ai-elite-9507/about?ref=67521860944147018da6145e3db6e51c)

**Stop collecting tools. Start building.**

</div>