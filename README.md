# Genga Studio - Creative Automation Pipeline

AI-powered marketing campaign generator that creates localized hero images and resized variants from product photos and brand assets.

## 🎯 Goal

Automate the creation of marketing campaign assets by generating hero images with AI, localizing them for different markets, and producing multiple size variants for various platforms.

## 🚀 Quick Start

### Setup
```bash
./setup.sh
```

This will:
- Create Python virtual environment
- Install all Python dependencies (including Playwright)
- Install Chromium browser (for HTML-to-image rendering)
- Set up frontend dependencies
- Initialize the database
- Create `.env` template

**Note**: Chromium installation works on macOS, Linux, and Windows. On Linux, you may need to install system dependencies with `playwright install-deps chromium` if you encounter issues.

### Run
```bash
./run.sh
```

- **Backend**: http://localhost:8000
- **Frontend**: http://localhost:5173

### Configuration

1. Edit `backend/.env` (created by setup.sh)
2. Add your OpenAI API key: `OPENAI_API_KEY=your_key_here`

**Performance Tip**: For faster processing during development, edit `backend/services/image_generator.py` line 91 and change `"quality": "auto"` to `"quality": "low"`.

## 🏗️ How It Works

1. **Input**: Upload product images, logos, and campaign brief
2. **Hero Generation**: AI creates hero images using GPT-5 image generation
3. **Localization**: Generates variants for different markets/languages
4. **Resizing**: Produces multiple size formats (social media, web, print)
5. **Output**: Download complete campaign asset package

## 🛠️ Tech Stack

**Backend**:
- FastAPI (Python) - REST API with SSE for real-time updates
- SQLAlchemy - Database ORM
- OpenAI GPT-5 - Image and text generation
- Pillow - Image processing

**Frontend**:
- Vue 3 - Reactive UI framework
- Vite - Build tool
- Tailwind CSS - Styling
- Radix Vue - UI components

## 🔄 Task Management & Real-Time Updates

### Current Architecture

The system uses a **Job → Subtask** hierarchy stored in SQLite:

- **Jobs**: Track overall campaign progress (status, progress %, current task)
- **Subtasks**: Individual atomic tasks (e.g., "Create Background", "Localize to FR") with status tracking, timing, and validation results
- **SSE (Server-Sent Events)**: Real-time progress streaming to the frontend via `/api/campaigns/{id}/stream`


### Scaling Considerations

For production use, this architecture should be replaced with:

- **Task Queue**: Celery, RQ, or AWS SQS for distributed task processing
- **Message Broker**: Redis or RabbitMQ for reliable task distribution
- **Worker Pool**: Multiple workers for parallel processing across machines

The current implementation works well for single-user/development scenarios but won't scale beyond a few concurrent campaigns.
