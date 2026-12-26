import AxeBuilder from '@axe-core/playwright'
import { expect, test } from '@playwright/test'

test('the service serves the locked dashboard', async ({ page }) => {
  await page.goto('/')
  await expect(page.getByRole('heading', { name: 'Locked' })).toBeVisible()
  await page.screenshot({ path: '../test-results/screenshots/locked-dashboard.png' })

  const { violations } = await new AxeBuilder({ page }).analyze()
  expect(violations).toEqual([])
})
