/**
 * React Application Entry Point
 * 
 * This is the main entry file for the React application.
 * It mounts the App component to the DOM and sets up global styles.
 */

import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App'
import './index.css'

// Mount React app to the root element
ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)
