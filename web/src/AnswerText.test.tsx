import { render, screen } from '@testing-library/react'
import { expect, test } from 'vitest'
import { AnswerText } from './AnswerText'

test('two IDs in one bracket become two links', () => {
  render(<AnswerText text="It learns in stages [1905.11604, 1808.06934]." />)
  const links = screen.getAllByRole('link')
  expect(links.map((a) => a.getAttribute('href'))).toEqual(['#1905.11604', '#1808.06934'])
})