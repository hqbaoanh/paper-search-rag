import { expect, test } from '@playwright/test'

const reply = {
  query: 'how do networks learn',
  answer: 'They learn in stages [1905.11604].',
  reason: null,
  papers: [
    { arxiv_id: '1808.06934', title: 'Backpropagation', abstract: 'About BP.', score: 0.6 },
    { arxiv_id: '1905.11604', title: 'SGD on Neural Networks', abstract: 'About SGD.', score: 0.5 },
  ],
}

test('a citation jumps to the paper it names', async ({ page }) => {
  await page.route('**/ask?*', (route) => route.fulfill({ json: reply }))
  await page.goto('/')
  await page.getByRole('textbox').fill('how do networks learn')
  await page.getByRole('button', { name: "Ask" }).click()
  await page.getByRole('link', { name: '[1905.11604]' }).click()
  await expect(page.locator('article:target')).toContainText('SGD on Neural Networks')
})