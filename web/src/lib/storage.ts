import { del, get, set } from 'idb-keyval'

/**
 * The only way to the tablet's storage (lint-enforced). Never throws: storage can be full, blocked
 * or broken, and the dashboard must keep working. Callers are told when something wasn't saved.
 */

/** The stored value, or undefined if there is none or it can't be read. */
export async function load(key: string): Promise<unknown> {
  try {
    return await get<unknown>(key)
  } catch (error) {
    report('read', key, error)
    return undefined
  }
}

/** Whether the value was saved. */
export async function save(key: string, value: unknown): Promise<boolean> {
  try {
    await set(key, value)
    return true
  } catch (error) {
    report('save', key, error)
    return false
  }
}

/** Whether the value was removed (also true if there was none). */
export async function remove(key: string): Promise<boolean> {
  try {
    await del(key)
    return true
  } catch (error) {
    report('remove', key, error)
    return false
  }
}

function report(action: string, key: string, error: unknown): void {
  console.warn(`Storage: could not ${action} "${key}"`, error)
}
