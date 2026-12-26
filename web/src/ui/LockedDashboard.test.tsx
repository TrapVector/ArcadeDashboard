import { render, screen } from '@testing-library/react'
import { expect, it } from 'vitest'

import { LockedDashboard } from './LockedDashboard'

it('says it is locked and offers nothing to tap', () => {
  render(<LockedDashboard />)
  expect(screen.getByRole('heading', { name: 'Locked' })).toBeVisible()
  expect(screen.queryByRole('button')).not.toBeInTheDocument()
})
