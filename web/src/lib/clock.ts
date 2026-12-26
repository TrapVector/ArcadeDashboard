/** The injectable clock. Nothing else in the app may read the time (lint-enforced). */
export interface Clock {
  now: () => Date
}

export const systemClock: Clock = { now: () => new Date() }

/** A clock for tests: stands still until told to move. */
export function fixedClock(start: Date): Clock & { advance: (milliseconds: number) => void } {
  let current = start.getTime()
  return {
    now: () => new Date(current),
    advance: (milliseconds) => {
      current += milliseconds
    },
  }
}
