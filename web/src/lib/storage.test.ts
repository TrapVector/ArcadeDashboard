import * as idb from 'idb-keyval'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { load, remove, save } from './storage'

// jsdom has no IndexedDB.
vi.mock('idb-keyval', () => ({ get: vi.fn(), set: vi.fn(), del: vi.fn() }))

describe('when storage works', () => {
  it('loads, saves and removes', async () => {
    vi.mocked(idb.get).mockResolvedValue(42)
    vi.mocked(idb.set).mockResolvedValue()
    vi.mocked(idb.del).mockResolvedValue()

    expect(await save('cursor', 42)).toBe(true)
    expect(idb.set).toHaveBeenCalledWith('cursor', 42)
    expect(await load('cursor')).toBe(42)
    expect(await remove('cursor')).toBe(true)
    expect(idb.del).toHaveBeenCalledWith('cursor')
  })
})

describe('when storage fails', () => {
  beforeEach(() => {
    vi.spyOn(console, 'warn').mockImplementation(() => undefined)
  })

  it('never throws, and says so', async () => {
    const broken = new Error('storage is full')
    vi.mocked(idb.get).mockRejectedValue(broken)
    vi.mocked(idb.set).mockRejectedValue(broken)
    vi.mocked(idb.del).mockRejectedValue(broken)

    expect(await load('cursor')).toBeUndefined()
    expect(await save('cursor', 42)).toBe(false)
    expect(await remove('cursor')).toBe(false)
    expect(console.warn).toHaveBeenCalledTimes(3)
  })
})
