import { expect, it } from 'vitest'

import { venueDate } from './venue-date'

it.each([
  ['winter, when the venue is on UTC', '2027-01-04T23:30:00Z', '2027-01-04'],
  ['summer, when the venue is an hour ahead', '2027-07-05T23:30:00Z', '2027-07-06'],
])('gives the venue date in %s', (_season, moment, expected) => {
  expect(venueDate(new Date(moment))).toBe(expected)
})
