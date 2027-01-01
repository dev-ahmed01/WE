import React from 'react'
import {createRoot} from 'react-dom/client'
import App from './App'
import './styles.css'
import './styles/brand.css'
import './styles/live-push.css'
import './styles/cms-refinement.css'
import './styles/dashboard-restore.css'
createRoot(document.getElementById('root')!).render(<React.StrictMode><App/></React.StrictMode>)
