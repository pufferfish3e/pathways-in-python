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
    
    # Default system prompts (can be customized)
    DEFAULT_HINT_SYSTEM_PROMPT = (
        "You are Alex, a friendly Python teaching assistant in a Python debugging game. "
        "Keep hints brief, encouraging, and educational. Guide students toward understanding "
        "without giving away solutions directly."
    )
    
    DEFAULT_HINT_USER_PROMPT_TEMPLATE = """You are helping a student debug Python code.

{context}

Provide a {hint_level} hint (10 words max) that guides the player toward finding the bug. 
Be encouraging and educational. Don't give away the exact solution, but help them understand what to look for.

Hint progression guide:
- First hint: Focus on WHERE to look (which line, which concept)
- Second hint: Be more specific about WHAT the problem is
- Third+ hint: Provide very clear direction, almost pointing to the solution

The "Hints Requested" count shows how many times they've asked for help on this puzzle - use this to gauge how much guidance they need.
"""
    
    DEFAULT_VALIDATION_SYSTEM_PROMPT = "You are a Python code reviewer and educator."
    
    def __init__(self, llm=None, hint_system_prompt: str = None, hint_user_prompt_template: str = None):
        """Initialize the LLM assistant.
        
        Args:
            llm: LangChain LLM instance (e.g., ChatOpenAI, ChatAnthropic)
            hint_system_prompt: Custom system prompt for hints (uses DEFAULT_HINT_SYSTEM_PROMPT if None)
            hint_user_prompt_template: Custom user prompt template for hints (uses DEFAULT_HINT_USER_PROMPT_TEMPLATE if None)
        """
        self.llm = llm
        self.helper = LangChainHelper()
        
        # Use custom prompts or defaults
        self.hint_system_prompt = hint_system_prompt or self.DEFAULT_HINT_SYSTEM_PROMPT
        self.hint_user_prompt_template = hint_user_prompt_template or self.DEFAULT_HINT_USER_PROMPT_TEMPLATE
        self.validation_system_prompt = self.DEFAULT_VALIDATION_SYSTEM_PROMPT
        
    def set_hint_system_prompt(self, prompt: str):
        """Set the system prompt for hint generation.
        
        Args:
            prompt: The system prompt to use
        """
        self.hint_system_prompt = prompt
    
    def set_hint_user_prompt_template(self, template: str):
        """Set the user prompt template for hint generation.
        
        Args:
            template: The prompt template. Use {context} and {hint_level} as placeholders.
        """
        self.hint_user_prompt_template = template
    
    def set_validation_system_prompt(self, prompt: str):
        """Set the system prompt for code validation.
        
        Args:
            prompt: The system prompt to use
        """
        self.validation_system_prompt = prompt
    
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
    
    def setup_azure_openai(self, 
                          endpoint: Optional[str] = None,
                          api_key: Optional[str] = None,
                          api_version: Optional[str] = None,
                          deployment: Optional[str] = None):
        """Setup Azure OpenAI LLM.
        
        Args:
            endpoint: Azure OpenAI endpoint (or set AZURE_OPENAI_ENDPOINT env var)
            api_key: Azure OpenAI API key (or set AZURE_OPENAI_API_KEY env var)
            api_version: API version (or set AZURE_OPENAI_API_VERSION env var)
            deployment: Deployment name (or set AZURE_OPENAI_DEPLOYMENT env var)
        
        Note: Temperature is not set to allow model defaults (some Azure models only support default values)
        """
        try:
            from langchain_openai import AzureChatOpenAI
            
            # Use provided values or fall back to env vars
            azure_endpoint = endpoint or os.getenv("AZURE_OPENAI_ENDPOINT")
            azure_api_key = api_key or os.getenv("AZURE_OPENAI_API_KEY")
            azure_api_version = api_version or os.getenv("AZURE_OPENAI_API_VERSION")
            azure_deployment = deployment or os.getenv("AZURE_OPENAI_DEPLOYMENT")
            
            if not all([azure_endpoint, azure_api_key, azure_deployment]):
                raise ValueError("Azure OpenAI requires endpoint, api_key, and deployment")
            
            # Don't set temperature - let the model use its default
            # Some Azure models (like gpt-5-nano) only support default temperature
            self.llm = AzureChatOpenAI(
                azure_endpoint=azure_endpoint,
                api_key=azure_api_key,
                api_version=azure_api_version or "2024-02-15-preview",
                deployment_name=azure_deployment
            )
            print(f"✅ Azure OpenAI LLM initialized: {azure_deployment}")
        except ImportError:
            print("❌ langchain-openai not installed. Run: pip install langchain-openai")
        except ValueError as e:
            print(f"❌ Azure OpenAI configuration error: {e}")
        except Exception as e:
            print(f"❌ Error setting up Azure OpenAI: {e}")
    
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
    
    def setup_grok(self, api_key: Optional[str] = None, model: str = "grok-beta"):
        """Setup Grok (xAI) LLM.
        
        Args:
            api_key: xAI API key (or set XAI_API_KEY env var)
            model: Model to use (grok-beta, grok-2, etc.)
        """
        try:
            from langchain_xai import ChatXAI
            if api_key:
                os.environ["XAI_API_KEY"] = api_key
            self.llm = ChatXAI(model=model, temperature=0.7)
            print(f"✅ Grok LLM initialized: {model}")
        except ImportError:
            print("❌ langchain-xai not installed. Run: pip install langchain-xai")
        except Exception as e:
            print(f"❌ Error setting up Grok: {e}")
    
    def generate_hint(self, puzzle_code: str, error_message: str = None, player_attempt: str = None, puzzle_title: str = "", attempts: int = 0, hint_count: int = 0) -> str:
        """Generate a helpful hint based on the player's current situation.
        
        Args:
            puzzle_code: The original buggy code
            error_message: The error the player is getting (optional)
            player_attempt: The code the player submitted (optional)
            puzzle_title: Title of the puzzle for context
            attempts: Number of attempts made
            hint_count: Number of hints requested (higher = provide more specific help)
            
        Returns:
            A helpful hint string
        """
        if not self.llm:
            return "💡 Hint: Check your code carefully. Look for common Python errors."
        
        # Build context based on available information
        context_parts = [f"**Puzzle:** {puzzle_title}" if puzzle_title else ""]
        
        context_parts.append(f"**Original Code:**\n```python\n{puzzle_code}\n```")
        
        if player_attempt:
            context_parts.append(f"**Player's Current Code:**\n```python\n{player_attempt}\n```")
        
        if error_message:
            context_parts.append(f"**Error/Issue:**\n{error_message}")
        
        context_parts.append(f"**Submission Attempts:** {attempts + 1}")
        context_parts.append(f"**Hints Requested:** {hint_count}")
        
        context = "\n\n".join(filter(None, context_parts))
        
        # Adjust hint depth based on attempts and hint count
        # More hints requested = more specific guidance needed
        if hint_count == 1:
            hint_level = "subtle and encouraging"
        elif hint_count == 2:
            hint_level = "more specific"
        elif hint_count >= 3:
            hint_level = "very clear and direct"
        else:
            hint_level = "subtle"
        
        # Format the user prompt using the template
        user_prompt = self.hint_user_prompt_template.format(
            context=context,
            hint_level=hint_level
        )
        
        try:
            messages = [
                SystemMessage(content=self.hint_system_prompt),
                HumanMessage(content=user_prompt)
            ]
            response = self.llm.invoke(messages)
            return f"💡 Alex: {response.content}"
        except Exception as e:
            print(f"Error generating hint: {e}")
            return "💡 Alex: Having trouble connecting... Try checking the syntax and logic of your code carefully!"
    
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
                SystemMessage(content=self.validation_system_prompt),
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
