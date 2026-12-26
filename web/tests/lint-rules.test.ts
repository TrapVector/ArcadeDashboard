// @vitest-environment node
// The architecture rules that ESLint enforces, checked by linting code that breaks them.
import { ESLint } from 'eslint'
import tseslint from 'typescript-eslint'
import { describe, expect, it } from 'vitest'

// The example files don't exist, so the rules that need type information are off here.
const eslint = new ESLint({ overrideConfig: tseslint.configs.disableTypeChecked })

async function brokenRules(code: string, filePath: string): Promise<(string | null)[]> {
  const [result] = await eslint.lintText(code, { filePath })
  return result?.messages.map((message) => message.ruleId) ?? []
}

describe('src/core', () => {
  it.each([
    ["import 'react'", 'no-restricted-imports'],
    ["import 'react-dom/client'", 'no-restricted-imports'],
    ["import '../ui/App'", 'no-restricted-imports'],
    ["import '../lib/storage'", 'no-restricted-imports'],
    ["import 'idb-keyval'", 'no-restricted-imports'],
    ['document.title', 'no-restricted-globals'],
    ["void fetch('/api')", 'no-restricted-globals'],
    ['localStorage.clear()', 'no-restricted-globals'],
    ['export const now = Date.now()', 'no-restricted-syntax'],
    ['export const now = new Date()', 'no-restricted-syntax'],
  ])('refuses %s', async (code, rule) => {
    expect(await brokenRules(code, 'src/core/example.ts')).toContain(rule)
  })

  it('allows pure code', async () => {
    const code = 'export const start = (now: Date) => new Date(now.getTime())\n'
    expect(await brokenRules(code, 'src/core/example.ts')).toEqual([])
  })
})

describe('everywhere else in src', () => {
  it.each([
    ["import 'idb-keyval'", 'no-restricted-imports'],
    ['localStorage.clear()', 'no-restricted-globals'],
    ['export const now = Date.now()', 'no-restricted-syntax'],
  ])('refuses %s', async (code, rule) => {
    expect(await brokenRules(code, 'src/ui/example.ts')).toContain(rule)
  })
})
