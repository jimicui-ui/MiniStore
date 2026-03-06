# MiniStore Back of House Portal

React-based kitchen display system for order fulfillment operations.

## Getting Started

### Prerequisites

- Node.js 18.x or higher
- npm, yarn, or pnpm
- Backend API running on http://localhost:8000

### Installation

1. Navigate to the backofhouse directory:
```bash
cd src/backofhouse
```

2. Install dependencies:
```bash
npm install
```

3. Configure environment variables:

The `.env` file should already exist with:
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

The app will be available at: `http://localhost:3003`

### Build

Build for production:
```bash
npm run build
```

### Project Structure

```
src/backofhouse/
├── src/
│   ├── components/       # Reusable React components
│   │   ├── common/       # Toast, ErrorBoundary
│   │   └── queue/        # OrderCard
│   ├── context/          # React context providers
│   │   ├── AuthContext.jsx
│   │   ├── LanguageContext.jsx
│   │   └── ToastContext.jsx
│   ├── pages/            # Page components
│   │   ├── Login.jsx
│   │   ├── PrepQueue.jsx
│   │   ├── OrderDetail.jsx
│   │   ├── MyOrders.jsx
│   │   └── Settings.jsx
│   ├── routes/           # Route configuration
│   │   ├── AppRoutes.jsx
│   │   └── ProtectedRoute.jsx
│   ├── services/         # API service layer
│   │   ├── api.js
│   │   ├── auth.js
│   │   ├── orders.js
│   │   ├── fulfillment.js
│   │   ├── orderItems.js
│   │   └── stores.js
│   ├── styles/          # Global styles
│   │   ├── index.css
│   │   └── toast.css
│   ├── utils/           # Utility functions
│   │   └── formatting.js
│   ├── App.jsx          # Main app component
│   └── main.jsx         # Entry point
├── package.json
├── vite.config.js
├── index.html
└── DEVELOPMENT.backofhouse.md  # Development guide
```

## Features

- **Prep Queue**: View orders with status "New" or "Preparing"
- **Item Status Management**: Update item status (pending → start_making → item_done → ready_for_pickup)
- **Mark as Working**: Assign orders to current user
- **Order Details**: View complete order information
- **Filtering**: Filter by status, prep station, assigned user
- **Multi-Language Support**: Switch between English, French, Chinese
- **Real-Time Updates**: Auto-refresh every 10 seconds

## Development Guide

See `DEVELOPMENT.backofhouse.md` for comprehensive development documentation.

## API Endpoints

All API calls are made to: `{VITE_API_BASE_URL}/api/{VITE_API_VERSION}`

Key endpoints:
- `GET /orders?status_in=New,Preparing&include_items=true` - Get prep queue
- `POST /orders/{id}/fulfillment/start` - Mark order as working
- `PUT /order-items/{id}/status` - Update item status
- `GET /orders/{id}` - Get order details

## License

Private - MiniStore Project
