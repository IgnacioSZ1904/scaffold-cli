import { fireEvent, render, screen } from '@testing-library/react'
import { expect, test } from 'vitest'
import App from './App'

test('el contador sube al pulsar el botón', () => {
  render(<App />)
  const button = screen.getByRole('button')

  fireEvent.click(button)

  expect(button.textContent).toBe('Clics: 1')
})
