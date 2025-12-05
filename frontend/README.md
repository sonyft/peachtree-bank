# Peachtree Bank Frontend

React + TypeScript frontend application for the Peachtree Bank transaction management system.

## Overview

This is a modern, type-safe React application built with:
- **React 18** - Latest React with hooks
- **TypeScript** - Full type safety
- **Vite** - Fast development and build tool
- **React Router** - Client-side routing
- **CSS Modules** - Scoped styling

## Features

- **User Authentication** - Login with JWT tokens
- **Transaction Management** - Create, view, and filter transactions
- **Real-time Status Updates** - Change transaction status with immediate UI feedback
- **Advanced Filtering** - Sort by date, contractor, or amount
- **Search Functionality** - Find transactions quickly
- **Responsive Design** - Works on desktop and mobile devices

## Technology Stack

- **Framework**: React 18 with TypeScript
- **Build Tool**: Vite (lightning-fast)
- **State Management**: React Context API
- **Routing**: React Router v6
- **Styling**: CSS (no external UI frameworks)

## Installation

### Prerequisites
- Node.js 16+ and npm/yarn
- Backend API running on http://localhost:8000

### Setup

1. Install dependencies:
```bash
npm install
```

2. Configure environment (optional):
```bash
# Create .env file (already has defaults)
# Edit if your backend runs on a different URL
```

## Running the Application

### Development
```bash
npm run dev
```

The application will start at `http://localhost:3000` and automatically reload on file changes.

### Production Build
```bash
npm run build
npm run preview
```

## Project Structure

```
frontend/
├── src/
│   ├── components/          # Reusable React components
│   │   ├── Header.tsx       # App header with user info
│   │   ├── TransactionForm.tsx    # Create transaction form
│   │   ├── TransactionList.tsx    # Display transaction list
│   │   └── TransactionDetail.tsx  # Detailed view of transaction
│   ├── pages/               # Page components
│   │   ├── LoginPage.tsx    # Authentication page
│   │   └── DashboardPage.tsx      # Main dashboard
│   ├── styles/              # CSS files
│   ├── App.tsx              # Root component with routing
│   ├── main.tsx             # React DOM mount point
│   └── index.css            # Global styles
├── index.html               # HTML entry point
├── package.json             # Dependencies
├── tsconfig.json            # TypeScript configuration
├── vite.config.ts           # Vite configuration
└── README.md                # This file
```

## Key Components

### Authentication Flow
1. User enters credentials on LoginPage
2. Login request sent to backend
3. JWT token received and stored
4. User redirected to Dashboard
5. Token used for all subsequent API calls

### Transaction Management
1. Create transactions using TransactionForm
2. View list of transactions in TransactionList
3. Click transaction to see details in TransactionDetail
4. Change transaction status from detail view
5. Changes update immediately in the UI

## API Integration

### Endpoints Used

**Authentication**
- `POST /api/auth/login` - User login
- `POST /api/auth/register` - User registration

**Transactions**
- `POST /api/transactions/` - Create transaction
- `GET /api/transactions/` - List transactions (with filters)
- `GET /api/transactions/{id}` - Get transaction details
- `PATCH /api/transactions/{id}` - Update transaction status

## Styling

The application uses pure CSS with:
- CSS Variables for theming
- Flexbox and CSS Grid for layout
- Responsive breakpoints for mobile
- Color scheme: Purple (#667eea) primary, with red/yellow/green status indicators

## Performance Optimizations

1. **Code Splitting** - Components loaded on demand
2. **Lazy Loading** - Routes loaded when needed
3. **Memoization** - Prevent unnecessary re-renders
4. **CSS Minification** - Smaller bundle size

## Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)
- Mobile browsers

## Development

### Code Quality
```bash
npm run type-check    # TypeScript type checking
npm run lint          # ESLint code analysis
```

### Environment Variables

Create a `.env` file:
```
VITE_API_BASE_URL=http://localhost:8000
```

## Design Decisions

1. **Context API over Redux** - Simpler state management for this project size
2. **CSS over Styled Components** - Better performance, easier debugging
3. **TypeScript Strict Mode** - Maximum type safety
4. **Functional Components** - Modern React patterns
5. **Vite over Create React App** - Faster development and build

## Future Enhancements

- [ ] Transaction export (CSV, PDF)
- [ ] Advanced analytics dashboard
- [ ] Recurring transactions
- [ ] Multi-user support
- [ ] Dark mode toggle
- [ ] Transaction categories
- [ ] Budget tracking
- [ ] Notifications system

## Deployment

### Build for Production
```bash
npm run build
```

### Deploy to:
- Vercel (recommended for Vite)
- Netlify
- AWS S3 + CloudFront
- Docker container

### Environment for Production
```
VITE_API_BASE_URL=https://api.peachtreebank.com
```

## Troubleshooting

### API Connection Issues
- Ensure backend is running on port 8000
- Check CORS configuration in backend
- Verify API_BASE_URL in .env

### Login Problems
- Ensure backend database is initialized
- Create test user first
- Check network tab in browser DevTools

### Build Errors
- Delete `node_modules` and run `npm install`
- Clear npm cache: `npm cache clean --force`
- Check Node.js version compatibility

## License

Pavel Kanchev
