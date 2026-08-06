# VisionChallan AI Frontend

A premium futuristic AI dashboard for traffic violation detection using YOLOv8.

## Tech Stack

- React 18.2
- TypeScript
- Vite
- TailwindCSS
- Framer Motion
- Axios
- Lucide React

## Design Style

- Tesla-inspired
- Android Automotive
- Smart Traffic Monitoring Center
- Cyberpunk
- Glassmorphism

## Features

- Upload images for detection
- Real-time bounding box visualization
- Detection summary cards
- API response viewer
- System health monitoring
- Responsive design (desktop-first)
- Dark theme with glassmorphism effects

## Architecture

```
src/
├── components/
│   ├── Navbar/
│   ├── ImageUploader/
│   ├── DetectionCanvas/
│   ├── DetectionCard/
│   ├── JsonViewer/
│   ├── HealthCard/
│   └── Footer/
├── hooks/
│   └── useDetection/
├── services/
│   └── apiClient.ts
├── types/
│   └── detection.ts
├── pages/
│   └── Home/
├── layouts/
│   └── MainLayout/
└── App.tsx
```

## Getting Started

### Prerequisites

- Node.js v18 or higher
- npm v8 or higher

### Installation

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

If you encounter dependency conflicts, try:
```bash
npm install --legacy-peer-deps
```

### Running the Development Server

1. Start the frontend development server:
```bash
npm run dev
```

The frontend will be available at http://localhost:5173

### Running with Vite Directly

If you encounter issues with npm scripts, you can also run:
```bash
npx vite
```

### Environment Variables

Create a `.env` file in the frontend directory with the following content:
```
VITE_API_BASE_URL=http://localhost:8000
```

## Building for Production

To build the production version:
```bash
npm run build
```

## Deployment

The built files will be in the `dist` directory and can be served using any static file server.

## Project Structure

- `src/` - Source code directory
- `public/` - Static assets
- `src/components/` - Reusable UI components
- `src/pages/` - Page components
- `src/hooks/` - Custom React hooks
- `src/services/` - API service layer
- `src/types/` - TypeScript interfaces
- `src/layouts/` - Layout components

## Troubleshooting

### Common Issues

1. **Dependency Conflicts**: If you see dependency errors, try:
   ```bash
   npm install --legacy-peer-deps
   ```

2. **Vite Not Found**: If you get "'vite' is not recognized" error:
   - Install Vite globally: `npm install -g vite`
   - Or run with npx: `npx vite`

3. **TypeScript Errors**: These are mostly due to development environment issues and won't affect runtime functionality.

### Running Both Frontend and Backend

1. Start the backend server (in the `backend` directory):
   ```bash
   cd backend
   pip install -r requirements.txt
   uvicorn main:app --reload
   ```

2. Start the frontend server (in the `frontend` directory):
   ```bash
   cd frontend
   npm run dev
   ```

The frontend will connect to the backend at `http://localhost:8000` by default.
