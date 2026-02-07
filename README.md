# Pathways in Python

A pygame application with BeautifulSoup4 and LangChain integration for web scraping and AI-powered features.

## Features

- 🎮 **Pygame**: Interactive game application framework
- 🔍 **BeautifulSoup4**: Web scraping and HTML parsing capabilities
- 🤖 **LangChain**: AI and language model integration
- ⚡ **UV**: Fast Python package management

## Prerequisites

- Python 3.10 or higher
- UV package manager (recommended) or pip

## Installation

### Using UV (Recommended)

UV is a fast Python package installer and resolver. Install it first:

```bash
# On macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# On Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Then install the project dependencies:

```bash
# Create a virtual environment and install dependencies
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
uv pip install -e .
```

### Using pip

Alternatively, you can use pip:

```bash
# Create a virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -e .
```

## Usage

Run the main application:

```bash
python main.py
```

### Controls

- **SPACE**: Test BeautifulSoup functionality
- **L**: Test LangChain functionality
- **ESC**: Quit the application

## Project Structure

```
pathways-in-python/
├── main.py                 # Main application entry point
├── src/
│   ├── __init__.py        # Package initialization
│   ├── config.py          # Configuration settings
│   ├── scraper.py         # BeautifulSoup web scraping utilities
│   └── langchain_helper.py # LangChain integration helpers
├── pyproject.toml         # Project dependencies and metadata
├── .python-version        # Python version specification
└── README.md              # This file
```

## Configuration

### LangChain Setup

To use LangChain with actual language models, you'll need to set up API keys:

1. Create a `.env` file in the project root:
   ```bash
   cp .env.example .env
   ```

2. Add your API keys to `.env`:
   ```
   OPENAI_API_KEY=your_openai_api_key_here
   ANTHROPIC_API_KEY=your_anthropic_api_key_here
   ```

3. The application will automatically load these environment variables.

## Development

### Install Development Dependencies

```bash
uv pip install -e ".[dev]"
```

### Code Formatting

```bash
# Format code with black
black .

# Lint with ruff
ruff check .
```

### Running Tests

```bash
pytest
```

## Examples

### Web Scraping with BeautifulSoup

```python
from src.scraper import WebScraper

scraper = WebScraper()
soup = scraper.fetch_and_parse("https://example.com")
text = scraper.extract_text(soup)
links = scraper.find_links(soup)
```

### Using LangChain

```python
from src.langchain_helper import LangChainHelper

helper = LangChainHelper()
messages = helper.build_prompt(
    user_input="How can I improve my game?",
    system_context="You are a helpful game development assistant."
)
```

## License

See [LICENSE](LICENSE) file for details.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.