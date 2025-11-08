# Genga Studio - Frontend

Modern Vue.js frontend for Genga Studio Campaign Builder using shadcn-style components.

## 🚀 Getting Started

### Prerequisites

- Node.js 18+ and npm/yarn/pnpm

### Installation

```bash
cd frontend
npm install
```

### Development

```bash
npm run dev
```

The app will be available at `http://localhost:5173`

### Build for Production

```bash
npm run build
```

The built files will be in the `dist` directory.

### Preview Production Build

```bash
npm run preview
```

## 🎨 Features

- **Modern UI**: Clean, professional design with shadcn-style components
- **Responsive**: Works perfectly on mobile, tablet, and desktop
- **Vue 3**: Latest Vue.js with Composition API
- **Tailwind CSS**: Utility-first styling
- **Type-safe**: Built with best practices
- **Dark Mode Ready**: Theme system built-in

## 📁 Project Structure

```
frontend/
├── src/
│   ├── components/
│   │   ├── ui/           # Reusable UI components
│   │   └── CampaignForm.vue
│   ├── lib/
│   │   └── utils.js      # Utility functions
│   ├── App.vue
│   ├── main.js
│   └── style.css
├── index.html
├── package.json
├── vite.config.js
└── tailwind.config.js
```

## 🎯 Components

### UI Components
- Button
- Input
- Textarea
- Card (with Header, Title, Description, Content)
- Label

### Main Components
- CampaignForm: Complete form for campaign configuration
- App: Main application layout

## 🛠️ Technologies

- **Vue 3**: Progressive JavaScript framework
- **Vite**: Next-generation frontend tooling
- **Tailwind CSS**: Utility-first CSS framework
- **Radix Vue**: Unstyled, accessible UI primitives
- **Lucide Vue**: Beautiful icon library

