# VidSnapAI

An AI-powered short video and Reel generator. Currently migrating from Flask to FastAPI, with PostgreSQL integration planned.

## Tech Stack

- Python
- FastAPI
- Jinja2
- HTML
- CSS
- PostgreSQL (planned)
- SQLAlchemy (planned)

## Project Status

🚧 Under Development — Flask to FastAPI migration in progress.

### Current Progress

- [x] FastAPI application setup
- [x] Jinja2 template integration
- [x] Static file configuration
- [ ] PostgreSQL integration
- [ ] Image upload functionality
- [ ] Gemini AI integration
- [ ] ElevenLabs voice generation
- [ ] Faster Whisper transcription
- [ ] MoviePy video generation
- [ ] Deployment

## How to Run

### 1. Clone the repository

```bash
git clone https://github.com/Chetanpatil2203/VidSnapAI.git
cd VidSnapAI
```

### 2. Install dependencies

```bash
uv sync
```

### 3. Start the FastAPI development server

```bash
uv run fastapi dev main.py
```

### 4. Open in your browser

- Application: http://127.0.0.1:8000
- API Documentation: http://127.0.0.1:8000/docs

## Environment Variables

Create a `.env` file for your API keys and database configuration.

Never commit your `.env` file to GitHub.

## Author

Chetan Patil