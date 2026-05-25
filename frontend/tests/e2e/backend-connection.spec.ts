import { expect, test } from '@playwright/test'

test('connects the Vue frontend to the FastAPI backend', async ({ page }) => {
  const email = `e2e.${Date.now()}@example.com`

  await page.goto('/auth/register')
  await page.getByLabel('Full name').fill('Panza E2E')
  await page.getByLabel('Email').fill(email)
  await page.getByLabel('Password').fill('Postman123!')

  const registerResponse = page.waitForResponse(
    (response) =>
      response.url().includes('/api/v1/auth/register') &&
      response.request().method() === 'POST',
  )

  await page.getByRole('button', { name: 'Create account' }).click()
  await expect((await registerResponse).status()).toBe(201)
  await expect(page).toHaveURL(/\/app\/profile/)

  await page.getByLabel('Biological Sex').selectOption('male')

  const profileResponse = page.waitForResponse(
    (response) =>
      response.url().endsWith('/api/v1/profile') && response.request().method() === 'PUT',
  )
  const summaryResponse = page.waitForResponse(
    (response) =>
      response.url().includes('/api/v1/food/summary/today') &&
      response.request().method() === 'GET',
  )
  const recommendationsResponse = page.waitForResponse(
    (response) =>
      response.url().endsWith('/api/v1/recommendations') &&
      response.request().method() === 'GET',
  )
  const historyResponse = page.waitForResponse(
    (response) =>
      response.url().includes('/api/v1/food/history') && response.request().method() === 'GET',
  )

  await page.getByRole('button', { name: 'Continue' }).click()
  const profileUpdate = await profileResponse
  await expect(profileUpdate.status()).toBe(200)
  await expect((await profileUpdate.json()).onboarding_completed).toBe(true)
  await expect(page).toHaveURL(/\/app\/dashboard/)

  const [summary, recommendations, history] = await Promise.all([
    summaryResponse,
    recommendationsResponse,
    historyResponse,
  ])

  await expect(summary.status()).toBe(200)
  await expect(recommendations.status()).toBe(200)
  await expect(history.status()).toBe(200)

  await expect(page.getByRole('heading', { name: 'Daily Dashboard' })).toBeVisible()
  await expect(page.getByText('AI Coach Suggestions')).toBeVisible()
})
