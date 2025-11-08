# Genga-Studio

## 🎨 Campaign Builder

A modern full-stack web application for creating marketing campaign configurations.

**Stack:**
- **Vue.js Frontend** - Modern, beautiful UI with shadcn-style components and Tailwind CSS
- **FastAPI Backend** - Python REST API for campaign management

## 🚀 Getting Started

### Quick Start (Full Stack)

1. **Start the Backend:**
```bash
./start-backend.sh
```
Backend will run on `http://localhost:8000`

2. **Start the Frontend (in another terminal):**
```bash
./start-frontend.sh
```
Frontend will run on `http://localhost:5173`

### Manual Setup

#### Backend (FastAPI)

1. Navigate to backend directory:
```bash
cd backend
```

2. Create and activate virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run the server:
```bash
python main.py
```

API will be available at:
- API: `http://localhost:8000`
- Docs: `http://localhost:8000/docs`

#### Frontend (Vue.js)

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Run development server:
```bash
npm run dev
```

App will open at `http://localhost:5173`

## 📋 Features

### Frontend (Vue.js)
- ✨ **Modern UI** - Clean, professional design with Adobe color scheme
- 📱 **Fully Responsive** - Works beautifully on mobile, tablet, and desktop
- 🎨 **Visual Color Pickers** - Intuitive color selection for brand guidelines
- 🔄 **Dynamic Forms** - Add/remove products and markets on the fly
- 📸 **Image Upload** - Upload product images with preview
- 📱 **Platform Presets** - Quick select aspect ratios for Instagram, TikTok, YouTube, Facebook
- 📂 **Load Examples** - Pre-fill with example campaign data
- 💾 **Backend Integration** - Automatically sends data to API
- ⚡ **Fast & Modern** - Built with Vue 3, Vite, and Tailwind CSS

### Backend (FastAPI)
- 🚀 **Fast API** - High-performance async Python framework
- 📝 **Data Validation** - Pydantic models for type safety
- 🔄 **CORS Enabled** - Ready for frontend integration
- 📚 **Auto Documentation** - Interactive API docs at `/docs`
- 🖨️ **Console Output** - Prints all received campaign data for debugging
- ✅ **Health Checks** - Monitor API status

## 📂 Project Structure

```
Genga-Studio/
├── frontend/              # Vue.js frontend
│   ├── src/
│   │   ├── components/   # UI components
│   │   │   ├── ui/       # Reusable UI components
│   │   │   └── CampaignForm.vue
│   │   ├── lib/          # Utilities
│   │   └── App.vue       # Main app
│   ├── public/           # Static assets
│   └── package.json
├── backend/               # FastAPI backend
│   ├── main.py           # API server
│   ├── requirements.txt  # Python dependencies
│   └── README.md
├── start-frontend.sh      # Frontend startup script
├── start-backend.sh       # Backend startup script
├── campaign_data.json     # Example campaign
└── assets/                # Image assets
```

## 💡 Usage

### Vue.js Frontend
1. Click "Load GreenTea+ Example" to pre-fill with sample data
2. Fill in or modify all required fields
3. Add/remove products and target markets as needed
4. Configure brand colors using the color pickers
5. Select aspect ratios by clicking the ratio buttons
6. Click "Generate JSON" to create your configuration
7. Download or copy the generated JSON

### Streamlit
1. Fill in all required fields (marked with *)
2. Add products (one per line)
3. Configure target markets
4. Define your target audience
5. Set brand guidelines using color pickers
6. Select aspect ratios
7. Click "Generate JSON" to create your configuration
8. Download the JSON file or save it locally

## 📄 Example

See `campaign_data.json` for an example campaign configuration.

## 🛠️ Technologies

### Vue.js Frontend
- **Vue 3** - Progressive JavaScript framework
- **Vite** - Next-generation frontend tooling
- **Tailwind CSS** - Utility-first CSS framework
- **Radix Vue** - Unstyled, accessible UI primitives
- **Lucide Vue** - Beautiful icon library

### Streamlit
- **Python 3.11+**
- **Streamlit 1.28+**

## 📸 Screenshots

The Vue.js frontend features:
- Clean, modern interface with professional design
- Responsive layout that works on all devices
- Intuitive form controls with visual feedback
- Real-time JSON preview and export
- Beautiful color pickers and interactive elements

## 🤝 Contributing

Feel free to submit issues and enhancement requests!

## 📝 License

See LICENSE file for details.
