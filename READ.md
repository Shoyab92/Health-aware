# HealthAware - AI Driven Public Health Chatbot

## Project Overview
HealthAware is an AI-driven public health chatbot for disease awareness. It allows users to enter symptoms and receive possible health issue suggestions, risk level, recovery tips, and preventive care awareness.

## Main Features
- User signup and login
- ChatGPT-style chatbot UI
- Real AI mode using Hugging Face API
- Offline rule-based fallback mode
- Symptom recognition
- Possible disease identification
- Risk level: Low, Medium, High
- Recovery tips
- Hindi and Kannada translation
- Voice input
- Chat history sidebar
- Admin dashboard
- Add, edit, and delete diseases
- Contact page
- Medical disclaimer

## Modules Used
1. User Interface
2. Query Processing
3. NLP / AI Model
4. Knowledge Base
5. Safety Filter
6. Response Generation
7. Admin Dashboard

## Technologies Used
- Python
- Flask
- SQLite
- HTML
- CSS
- JavaScript
- Hugging Face API
- Deep Translator

## How to Run
```bash
pip install flask werkzeug huggingface_hub deep-translator
set HF_TOKEN=your_huggingface_token_here
python app.py