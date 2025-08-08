# Models Directory

This directory is used to store offline models for Speechify.

## Required Models

### 1. LLM Model for AI Assistant

Download a GGUF model file (e.g., llama-2-7b-chat.Q4_K_M.gguf) and place it in this directory.
You can find GGUF models at https://huggingface.co/TheBloke

Example download command (execute from the project root):
```bash
wget https://huggingface.co/TheBloke/Llama-2-7B-Chat-GGUF/resolve/main/llama-2-7b-chat.Q4_K_M.gguf -P models/
