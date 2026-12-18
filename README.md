# YouTube RAG Assistant

An AI-powered YouTube Video Question Answering application built using Retrieval-Augmented Generation (RAG).

## Features
- Extracts transcripts from YouTube videos.
- Splits transcripts into manageable chunks.
- Generates embeddings using Google Gemini.
- Stores and retrieves relevant chunks using ChromaDB.
- Answers user questions based on video content.
- FastAPI backend and Streamlit frontend.

## Tech Stack
- Python
- FastAPI
- Streamlit
- LangChain
- Google Gemini
- ChromaDB
- YouTube Transcript API

## Project Structure
```text
Youtube-RAG-Assistant/
├── backend/
│   ├── code.py
│   └── requirements.txt
├── frontend/
│   ├── app.py
│   └── requirements.txt
├── .gitignore
└── README.md
```

## Setup

1. Clone the repository.
2. Install backend and frontend dependencies.
3. Configure your Google Gemini API key using an environment variable.
4. Run the FastAPI backend.
5. Run the Streamlit frontend.

## Future Improvements
- Multi-user support
- Persistent vector storage
- Improved conversation memory
- Usage limits and authentication
