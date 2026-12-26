import { expect, it } from 'vitest'

import { fixedClock, systemClock } from './clock'

it('reads the real time', () => {
  expect(systemClock.now().getTime()).toBeGreaterThan(new Date('2026-12-01').getTime())
})

it('stands still until told to move', () => {
  const clock = fixedClock(new Date('2027-01-04T12:00:00Z'))
  expect(clock.now()).toEqual(clock.now())
  clock.advance(120_000)
  expect(clock.now().toISOString()).toBe('2027-01-04T12:02:00.000Z')
})
