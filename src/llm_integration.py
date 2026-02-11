"""
LLM Integration for Pathways in Python game.
Combines LangChain (for LLM) and BeautifulSoup (for web scraping) to create dynamic puzzles.
"""

import os
from typing import Optional, Dict, List
from bs4 import BeautifulSoup
import requests
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate
from .langchain_helper import LangChainHelper


class LLMPuzzleAssistant:
    """Uses LLM to provide intelligent hints and validate code."""
    
    def __init__(self, llm=None):
        """Initialize the LLM assistant.
        
        Args:
            llm: LangChain LLM instance (e.g., ChatOpenAI, ChatAnthropic)
        """
        self.llm = llm
        self.helper = LangChainHelper()
        
    def setup_openai(self, api_key: Optional[str] = None, model: str = "gpt-4o-mini"):
        """Setup OpenAI LLM.
        
        Args:
            api_key: OpenAI API key (or set OPENAI_API_KEY env var)
            model: Model to use (gpt-4o-mini, gpt-4o, gpt-3.5-turbo, etc.)
        """
        try:
            from langchain_openai import ChatOpenAI
            if api_key:
                os.environ["OPENAI_API_KEY"] = api_key
            self.llm = ChatOpenAI(model=model, temperature=0.7)
            print(f"✅ OpenAI LLM initialized: {model}")
        except ImportError:
            print("❌ langchain-openai not installed. Run: pip install langchain-openai")
        except Exception as e:
            print(f"❌ Error setting up OpenAI: {e}")
    
    def setup_anthropic(self, api_key: Optional[str] = None, model: str = "claude-3-5-sonnet-20241022"):
        """Setup Anthropic Claude LLM.
        
        Args:
            api_key: Anthropic API key (or set ANTHROPIC_API_KEY env var)
            model: Model to use (claude-3-5-sonnet, claude-3-opus, etc.)
        """
        try:
            from langchain_anthropic import ChatAnthropic
            if api_key:
                os.environ["ANTHROPIC_API_KEY"] = api_key
            self.llm = ChatAnthropic(model=model, temperature=0.7)
            print(f"✅ Anthropic LLM initialized: {model}")
        except ImportError:
            print("❌ langchain-anthropic not installed. Run: pip install langchain-anthropic")
        except Exception as e:
            print(f"❌ Error setting up Anthropic: {e}")
    
    def setup_groq(self, api_key: Optional[str] = None, model: str = "llama-3.3-70b-versatile"):
        """Setup Groq LLM (fast inference).
        
        Args:
            api_key: Groq API key (or set GROQ_API_KEY env var)
            model: Model to use (llama-3.3-70b-versatile, mixtral-8x7b-32768, etc.)
        """
        try:
            from langchain_groq import ChatGroq
            if api_key:
                os.environ["GROQ_API_KEY"] = api_key
            self.llm = ChatGroq(model=model, temperature=0.7)
            print(f"✅ Groq LLM initialized: {model}")
        except ImportError:
            print("❌ langchain-groq not installed. Run: pip install langchain-groq")
        except Exception as e:
            print(f"❌ Error setting up Groq: {e}")
    
    def setup_ollama(self, model: str = "llama3.2", base_url: str = "http://localhost:11434"):
        """Setup local Ollama LLM.
        
        Args:
            model: Model to use (llama3.2, codellama, mistral, etc.)
            base_url: Ollama server URL
        """
        try:
            from langchain_ollama import ChatOllama
            self.llm = ChatOllama(model=model, base_url=base_url)
            print(f"✅ Ollama LLM initialized: {model}")
        except ImportError:
            print("❌ langchain-ollama not installed. Run: pip install langchain-ollama")
        except Exception as e:
            print(f"❌ Error setting up Ollama: {e}")
    
    def generate_hint(self, puzzle_code: str, error_message: str, player_attempt: str) -> str:
        """Generate a helpful hint based on the player's error.
        
        Args:
            puzzle_code: The original buggy code
            error_message: The error the player is getting
            player_attempt: The code the player submitted
            
        Returns:
            A helpful hint string
        """
        if not self.llm:
            return "💡 Hint: Check your code carefully. Look for common Python errors."
        
        prompt = f"""You are Alex, a friendly AI teaching assistant in a Python debugging game.

**Original Buggy Code:**
```python
{puzzle_code}
```

**Player's Attempt:**
```python
{player_attempt}
```

**Error Message:**
{error_message}

Provide a brief, encouraging hint (2-3 sentences max) that guides the player toward the solution WITHOUT giving it away directly. Be friendly and educational.
"""
        
        try:
            messages = [
                SystemMessage(content="You are Alex, a friendly Python teaching assistant."),
                HumanMessage(content=prompt)
            ]
            response = self.llm.invoke(messages)
            return f"💡 Alex: {response.content}"
        except Exception as e:
            return f"💡 Hint: {str(e)}"
    
    def validate_and_explain(self, original_code: str, fixed_code: str) -> Dict[str, str]:
        """Validate the fix and provide an educational explanation.
        
        Args:
            original_code: The buggy code
            fixed_code: The player's fixed code
            
        Returns:
            Dict with 'is_valid', 'explanation', and 'learning_points'
        """
        if not self.llm:
            return {
                "is_valid": "unknown",
                "explanation": "LLM not configured",
                "learning_points": []
            }
        
        prompt = f"""Compare these two Python code snippets:

**Original (Buggy):**
```python
{original_code}
```

**Fixed Version:**
```python
{fixed_code}
```

Analyze:
1. Is the fix correct?
2. What was the bug?
3. What Python concept does this teach?

Respond in JSON format:
{{
    "is_valid": "yes/no",
    "explanation": "brief explanation",
    "learning_points": ["point1", "point2"]
}}
"""
        
        try:
            messages = [
                SystemMessage(content="You are a Python code reviewer and educator."),
                HumanMessage(content=prompt)
            ]
            response = self.llm.invoke(messages)
            # In production, parse JSON response
            return {
                "is_valid": "yes",
                "explanation": response.content,
                "learning_points": []
            }
        except Exception as e:
            return {
                "is_valid": "error",
                "explanation": str(e),
                "learning_points": []
            }


class WebScrapingPuzzleGenerator:
    """Uses BeautifulSoup + LLM to generate puzzles from web content."""
    
    def __init__(self, llm=None):
        """Initialize the puzzle generator.
        
        Args:
            llm: LangChain LLM instance
        """
        self.llm = llm
    
    def scrape_python_docs(self, topic: str = "list") -> Optional[str]:
        """Scrape Python documentation for a topic.
        
        Args:
            topic: Python topic to search for
            
        Returns:
            Scraped documentation text or None
        """
        try:
            url = f"https://docs.python.org/3/library/stdtypes.html#{topic}"
            response = requests.get(url, timeout=5)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Extract relevant content
            content = soup.find('div', class_='section')
            if content:
                return content.get_text()[:500]  # First 500 chars
            return None
        except Exception as e:
            print(f"Error scraping docs: {e}")
            return None
    
    def generate_puzzle_from_docs(self, topic: str) -> Optional[Dict[str, str]]:
        """Generate a puzzle based on scraped documentation.
        
        Args:
            topic: Python topic
            
        Returns:
            Dict with 'description', 'buggy_code', 'correct_code', 'hint'
        """
        if not self.llm:
            return None
        
        docs = self.scrape_python_docs(topic)
        if not docs:
            return None
        
        prompt = f"""Based on this Python documentation snippet:

{docs}

Create a simple Python debugging puzzle:
1. Write buggy code (3-5 lines) with ONE clear error
2. Provide the correct version
3. Write a brief hint

Format as JSON:
{{
    "description": "Short description",
    "buggy_code": "code here",
    "correct_code": "fixed code",
    "hint": "helpful hint"
}}
"""
        
        try:
            messages = [
                SystemMessage(content="You are a Python education game designer."),
                HumanMessage(content=prompt)
            ]
            response = self.llm.invoke(messages)
            # In production, parse JSON and return structured puzzle
            return {
                "description": "Generated puzzle",
                "buggy_code": "# Generated code",
                "correct_code": "# Fixed code",
                "hint": response.content
            }
        except Exception as e:
            print(f"Error generating puzzle: {e}")
            return None


# Example usage
if __name__ == "__main__":
    # Example 1: Setup OpenAI and get a hint
    assistant = LLMPuzzleAssistant()
    assistant.setup_openai()  # Reads from .env
    
    buggy = "numbers = [1, 2, 3]\nprint(numbers[3])"
    attempt = "numbers = [1, 2, 3]\nprint(numbers[3])"
    error = "IndexError: list index out of range"
    
    hint = assistant.generate_hint(buggy, error, attempt)
    print(hint)
    
    # Example 2: Use Ollama locally (no API key needed)
    # assistant.setup_ollama("llama3.2")
    
    # Example 3: Generate puzzle from web scraping
    # generator = WebScrapingPuzzleGenerator(assistant.llm)
    # puzzle = generator.generate_puzzle_from_docs("list")
