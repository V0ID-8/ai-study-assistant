"""
Application configuration.

Loads settings from the .env file. With a local Ollama model there is no
secret API key to protect; these values simply let you switch models or
point at a different Ollama host without editing code.
"""

import os

from dotenv import load_dotenv

# Read the .env file in the backend folder into the environment.
load_dotenv()

# The local Ollama model to use. Override in .env via OLLAMA_MODEL.
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:7b-instruct")

# Address of the local Ollama server.
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")