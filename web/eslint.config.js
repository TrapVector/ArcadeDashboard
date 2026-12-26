// @ts-check
import js from '@eslint/js'
import { defineConfig, globalIgnores } from 'eslint/config'
import reactHooks from 'eslint-plugin-react-hooks'
import tseslint from 'typescript-eslint'

// A later block's options replace an earlier block's for the same rule, so the shared parts of the
// architecture rules are named here and repeated where they apply.
const storageOnly = {
  name: 'idb-keyval',
  message: 'Storage goes through src/lib/storage.ts.',
}
const browserStorage = ['localStorage', 'sessionStorage', 'indexedDB'].map((name) => ({
  name,
  message: 'Storage goes through src/lib/storage.ts.',
}))
const clockOnly = [
  {
    selector: "MemberExpression[object.name='Date'][property.name='now']",
    message: 'Use the injected clock (src/lib/clock.ts).',
  },
  {
    selector: "NewExpression[callee.name='Date'][arguments.length=0]",
    message: 'Use the injected clock (src/lib/clock.ts).',
  },
  {
    selector: "CallExpression[callee.name='Date']",
    message: 'Use the injected clock (src/lib/clock.ts).',
  },
]

export default defineConfig(
  globalIgnores(['dist', 'coverage', 'src/lib/api-types.ts']),
  js.configs.recommended,
  tseslint.configs.strictTypeChecked,
  reactHooks.configs.flat.recommended,
  {
    languageOptions: {
      parserOptions: { projectService: { allowDefaultProject: ['eslint.config.js'] } },
    },
  },
  {
    files: ['src/**/*.{ts,tsx}'],
    rules: {
      'no-restricted-imports': ['error', { paths: [storageOnly] }],
      'no-restricted-globals': ['error', ...browserStorage],
      'no-restricted-syntax': ['error', ...clockOnly],
    },
  },
  {
    files: ['src/lib/storage.ts', 'src/lib/storage.test.ts'],
    rules: { 'no-restricted-imports': 'off' },
  },
  { files: ['src/lib/clock.ts'], rules: { 'no-restricted-syntax': 'off' } },
  {
    // Core is pure TypeScript: no React, no DOM, nothing from the layers above.
    files: ['src/core/**/*.{ts,tsx}'],
    rules: {
      'no-restricted-imports': [
        'error',
        {
          paths: [storageOnly],
          patterns: [
            {
              regex: '^(react|react-dom|@testing-library)(/|$)',
              message: 'Core is pure: no React.',
            },
            { regex: '(^|/)(ui|lib)(/|$)', message: 'Core does not import the layers above it.' },
            { regex: '^node:', message: 'Core is pure: no platform imports.' },
          ],
        },
      ],
      'no-restricted-globals': [
        'error',
        ...browserStorage,
        ...['window', 'document', 'navigator', 'location', 'fetch', 'self', 'globalThis'].map(
          (name) => ({ name, message: 'Core is pure: no browser.' }),
        ),
        ...['setTimeout', 'setInterval', 'requestAnimationFrame'].map((name) => ({
          name,
          message: 'Core is pure: no timers.',
        })),
      ],
    },
  },
)
