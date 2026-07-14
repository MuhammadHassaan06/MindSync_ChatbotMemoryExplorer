# MindSync - Chatbot Memory Explorer

A Streamlit-based chatbot app that explores conversational memory and AI responses with a polished interface.

## Features
- Interactive chatbot UI
- Memory-aware conversation experience
- Sidebar controls for token and message settings
- Support for API keys from environment variables

## Requirements
- Python 3.9+
- Streamlit
- openai
- python-dotenv

## Installation

1. Clone the repository
2. Install dependencies:

```bash
pip install streamlit openai python-dotenv
```

3. Create a local environment file:

```bash
copy .env.example .env
```

4. Add your API key to the `.env` file:

```env
XAI_API_KEY=your_api_key_here
```

## Run Locally

```bash
streamlit run app.py
```

## Environment Variables
This app reads the following environment variables:
- `XAI_API_KEY`
- `GROQ_API_KEY` (fallback)

## Deployment Notes
For deployment platforms like Vercel or similar services:
- Do not commit your real `.env` file
- Set the API key as an environment variable in the deployment platform
- Use the same variable name: `XAI_API_KEY` or `GROQ_API_KEY`

## Project Structure
- `app.py` - Main Streamlit application
- `chatbot_memory.ipynb` - Notebook version of the project

## Notes
- Keep your API keys private
- Do not upload secrets to GitHub
