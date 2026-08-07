# VisionChallan AI - Mobile Application

A production-ready Flutter application for helmet detection using computer vision.

## Features

- **Live Camera Preview**: Real-time camera feed with detection overlay
- **Capture Frame**: Manual frame capture functionality
- **Auto Capture**: Automatic frame capture every 500ms
- **Helmet Detection**: Green bounding boxes for helmets, red for no-helmet
- **Confidence Display**: Shows detection confidence percentage
- **Detection Count**: Displays helmet/no-helmet counts
- **Backend Latency**: Shows processing time from backend
- **Expandable JSON Panel**: View raw detection data
- **Responsive Design**: Adapts to different screen sizes
- **Dark Futuristic UI**: Modern dark theme with Material 3 design
- **Riverpod State Management**: Efficient state handling
- **Dio for API Calls**: Robust HTTP client
- **Camera Integration**: Full camera functionality with permissions

## Project Structure

```
lib/
├── core/                 # Core configurations and utilities
├── services/             # API services and business logic
├── models/               # Data models
├── providers/            # Riverpod state providers
├── widgets/              # Reusable UI components
├── screens/              # Application screens
└── utils/                # Utility functions
```

## Screens

### 1. Splash Screen
- Loading animation with app branding
- Automatic navigation to home screen after 3 seconds

### 2. Home Screen
- Live camera preview
- Capture frame button
- Auto capture toggle
- Detection statistics (helmet count, no-helmet count, total)
- Backend latency indicator
- Raw JSON data panel

## Dependencies

- `flutter`: Flutter SDK
- `camera`: Camera plugin for Flutter
- `permission_handler`: Permission management
- `flutter_riverpod`: State management
- `dio`: HTTP client
- `flutter_svg`: SVG support
- `intl`: Internationalization
- `path_provider`: File system access
- `path`: Path manipulation

## Setup Instructions

1. Clone the repository
2. Navigate to the `mobile` directory
3. Run `flutter pub get` to install dependencies
4. Connect a device or start an emulator
5. Run `flutter run` to start the application

## API Integration

The application sends captured frames to the FastAPI backend at:
```
POST http://<BACKEND_IP>:8000/api/v1/detect
```

The request is a multipart form data with an image field named `image`.

## Future Expansion

The architecture is designed to support future features like:
- Number plate detection
- Additional object detection models
- Enhanced UI components
- Offline mode capabilities

## Design Principles

- **Material 3**: Utilizes latest Material Design guidelines
- **Dark Theme**: Futuristic dark UI with appropriate contrast
- **Responsive Layout**: Adapts to different screen sizes
- **Reusable Components**: Modular widget design
- **Clean Architecture**: Separation of concerns
- **Type Safety**: Strong typing throughout the codebase