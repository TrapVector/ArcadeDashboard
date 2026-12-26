import './index.css'

import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'

import { LockedDashboard } from './ui/LockedDashboard'

const root = document.getElementById('root')
if (!root) throw new Error('index.html has no #root')
createRoot(root).render(
  <StrictMode>
    <LockedDashboard />
  </StrictMode>,
)
