import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, expect, test, vi } from 'vitest'
import App from './App'

const paper = { arxiv_id: '1', title: 'Gini', abstract: 'Inequality', score: 0.9 }

function fakeApi(body: object, status = 200) {
  vi.stubGlobal('fetch', async () => new Response(JSON.stringify(body), { status }))
}

async function askSomething() {
  render(<App />)
  await userEvent.type(screen.getByRole('textbox'), 'gini')
  await userEvent.click(screen.getByRole('button', { name: 'Ask' }))
}

afterEach(() => vi.unstubAllGlobals())

test('shows the papers when the LLM is down', async () => {
  fakeApi({ query: 'gini', answer: null, reason: 'llm unavailable', papers: [paper] })
  await askSomething()
  expect(await screen.findByText(/closest papers/)).toBeTruthy()
  expect(screen.getByText('Gini')).toBeTruthy()
})

test('shows an error when the API fails', async () => {
    fakeApi({}, 500)
    await askSomething()
    expect((await screen.findByRole('alert')).textContent).toMatch(/went wrong/)
    expect(screen.getByRole('button', { name: 'Ask' })).toHaveProperty('disabled', false)
  })