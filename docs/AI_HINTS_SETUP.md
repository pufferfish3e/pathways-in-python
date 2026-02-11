# AI-Powered Hints Setup Guide

The game now features **AI-powered dynamic hints** using language models! This guide will help you set up AI hints.

## 🎯 Features

-   **Dynamic Hints**: AI analyzes your code and errors to provide personalized hints
-   **Progressive Difficulty**: Hints get more specific as you make more attempts
-   **Context-Aware**: Uses your current code, errors, and attempt history
-   **Multiple Providers**: Support for Grok (xAI), Groq, OpenAI, and Anthropic

## 🚀 Quick Setup

### Option 1: Azure OpenAI - Recommended for Enterprise

If you have Azure OpenAI access, this is the best option.

1. Get your Azure OpenAI credentials from Azure Portal
2. Add to your `.env` file:
    ```bash
    AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
    AZURE_OPENAI_API_KEY=your_azure_key_here
    AZURE_OPENAI_API_VERSION=2024-02-15-preview
    AZURE_OPENAI_DEPLOYMENT=your_deployment_name
    ```
3. Install the dependency:
    ```bash
    pip install langchain-openai
    ```

### Option 2: Grok (xAI)

Grok is Elon Musk's latest AI model with excellent coding capabilities.

1. Get your API key from [https://console.x.ai/](https://console.x.ai/)
2. Create a `.env` file in the project root:
    ```bash
    XAI_API_KEY=your_xai_api_key_here
    ```
3. Install the dependency:
    ```bash
    pip install langchain-xai
    ```

### Option 3: Groq - Fast & Free

Groq offers fast inference with a generous free tier.

1. Get your API key from [https://console.groq.com/](https://console.groq.com/)
2. Add to `.env`:
    ```bash
    GROQ_API_KEY=your_groq_api_key_here
    ```
3. Install the dependency:
    ```bash
    pip install langchain-groq
    ```

### Option 4: OpenAI

Classic option with GPT models.

1. Get your API key from [https://platform.openai.com/](https://platform.openai.com/)
2. Add to `.env`:
    ```bash
    OPENAI_API_KEY=your_openai_api_key_here
    ```
3. Install the dependency:
    ```bash
    pip install langchain-openai
    ```

### Option 5: Anthropic Claude

High-quality responses from Claude.

1. Get your API key from [https://console.anthropic.com/](https://console.anthropic.com/)
2. Add to `.env`:
    ```bash
    ANTHROPIC_API_KEY=your_anthropic_api_key_here
    ```
3. Install the dependency:
    ```bash
    pip install langchain-anthropic
    ```

## 🎮 How It Works

### In-Game Usage

1. **Interact with a puzzle object** (press E)
2. **Try solving the puzzle** (press ENTER to submit)
3. **Press H for a hint** when you need help
4. The AI will analyze:
    - Your current code
    - The original buggy code
    - Any errors you're getting
    - How many attempts you've made
5. Get a personalized hint instantly!

### Hint Progression

-   **First hint** (0-2 attempts): Subtle guidance on WHERE to look
-   **Second hint** (3-4 attempts): More specific about WHAT the problem is
-   **Later hints** (5+ attempts): Very clear direction toward the solution

## 🎨 Customizing AI Prompts

You can easily customize how the AI responds by modifying the system prompts!

### Quick Customization

Edit `src/states/puzzle_state.py` and uncomment/modify the prompt customization section:

```python
# In puzzle_state.py, around line 60:
self.llm_assistant = LLMPuzzleAssistant()

# Customize Alex's personality
self.llm_assistant.set_hint_system_prompt(
    "You are Alex, a witty and sarcastic Python teaching assistant who uses humor!"
)

# Customize hint format
self.llm_assistant.set_hint_user_prompt_template(
    """Debug this Python puzzle!
    {context}
    Drop a {hint_level} hint! Keep it short and fun!"""
)
```

### Available Prompt Variables

**System Prompt** - Defines Alex's personality and style:

-   `llm_assistant.set_hint_system_prompt(prompt)`
-   Controls tone, style, and teaching approach
-   Affects all hints globally

**User Prompt Template** - Defines hint structure:

-   `llm_assistant.set_hint_user_prompt_template(template)`
-   Use `{context}` placeholder for puzzle details
-   Use `{hint_level}` placeholder for difficulty (auto-set based on attempts)

### Example Styles

**Casual & Fun:**

```python
self.llm_assistant.set_hint_system_prompt(
    "You are Alex, a chill coding buddy who makes learning fun with emojis and jokes!"
)
```

**Formal & Academic:**

```python
self.llm_assistant.set_hint_system_prompt(
    "You are a professional Python instructor providing technical guidance with proper terminology."
)
```

**Beginner-Friendly:**

```python
self.llm_assistant.set_hint_system_prompt(
    "You are Alex, a patient teacher for complete beginners. Use simple words and avoid jargon!"
)
```

### More Examples

See `examples_custom_prompts.py` for complete examples of different hint styles!

### Fallback Behavior

If no API keys are configured, the game will:

-   Still work perfectly fine
-   Use static pre-written hints instead
-   Display a message suggesting AI setup

## 🔧 Technical Details

### Priority Order

The game tries AI providers in this order:

1. Azure OpenAI - `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_DEPLOYMENT`
2. Grok (xAI) - `XAI_API_KEY`
3. Groq - `GROQ_API_KEY`
4. OpenAI - `OPENAI_API_KEY`
5. Anthropic - `ANTHROPIC_API_KEY`
6. Static fallback (no API needed)

### Environment Variables

The game automatically loads `.env` files using `python-dotenv`. Just create a `.env` file in the project root with your API keys.

### Hint-Free Objects

Some objects in the game are decorative (like cabinets or plants) and don't have puzzles. The H key will only work when you're actively editing a puzzle object's code.

## 💡 Tips

-   **Grok is recommended** for best coding hints and competitive pricing
-   **Groq is great** for fast responses and free tier testing
-   **Try requesting multiple hints** - they become more helpful with each attempt
-   **No API key? No problem!** The game still provides good static hints

## 🐛 Troubleshooting

### "No AI API keys found" message

-   Make sure your `.env` file is in the project root directory
-   Check that the variable names are exact (e.g., `XAI_API_KEY`, not `XAIAPI_KEY`)
-   Ensure you've installed the corresponding langchain package

### Hints not generating

-   Check your internet connection
-   Verify your API key is valid
-   Look for error messages in the terminal
-   The game will automatically fall back to static hints if AI fails

### H key not working

-   Make sure you're interacting with a puzzle object (not decorative objects)
-   Verify the terminal is open (press E to interact with an object first)
-   Check that a puzzle is loaded (look for the puzzle title)

## 📝 Example .env File

```bash
# Copy this to .env and add your actual API keys
Azure OpenAI (recommended for enterprise)
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_KEY=your_azure_key
AZURE_OPENAI_API_VERSION=2024-02-15-preview
AZURE_OPENAI_DEPLOYMENT=gpt-4

# Grok (great for coding
# Grok (recommended)
XAI_API_KEY=xai-abc123...

# Groq (fast and free)
GROQ_API_KEY=gsk_abc123...

# OpenAI (classic)
OPENAI_API_KEY=sk-abc123...

# Anthropic (high quality)
ANTHROPIC_API_KEY=sk-ant-abc123...
```

## 🎓 For Educators

AI hints are designed to be **educational**, not solution-giving:

-   Hints guide students toward understanding, not copying
-   Progressive difficulty encourages independent problem-solving
-   Context-aware responses address specific student mistakes
-   Students still need to write and understand the code themselves

## 🤝 Contributing

Want to add support for more AI providers? Check out `src/llm_integration.py` and follow the existing pattern for adding new providers.

---

Happy coding! 🎮✨
