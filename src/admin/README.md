# MiniStore Admin Portal

React-based admin interface for MiniStore store management system.

## Getting Started

### Prerequisites

- Node.js 18.x or higher
- npm, yarn, or pnpm
- Backend API running on http://localhost:8000

### Installation

1. Install dependencies:
```bash
npm install
```

2. Create `.env` file (copy from `.env.example`):
```bash
cp .env.example .env
```

3. Update `.env` with your configuration:
```env
VITE_API_BASE_URL=http://localhost:8000
VITE_API_VERSION=v1
VITE_ENVIRONMENT=development
```

### Development

Start the development server:
```bash
npm run dev
```

The app will be available at http://localhost:3000

### Build

Build for production:
```bash
npm run build
```

### Project Structure

```
src/
├── components/     # Reusable React components
├── context/        # React context providers
├── pages/          # Page components
├── routes/         # Route configuration
├── services/       # API service layer
├── styles/         # Global styles
└── utils/          # Utility functions
```

## Development Status

See `DEVELOPMENT_STEPS.md` for detailed development progress.

## Documentation

- **Development Guide**: `DEVELOPMENT.md`
- **Development Steps**: `DEVELOPMENT_STEPS.md`
- **Requirements**: `../doc/requirement.admin.md`
