import { render, screen } from '@testing-library/react';
import { MemoryRouter, Routes, Route } from 'react-router-dom';
import userEvent from '@testing-library/user-event';
import PageNotFound from './PageNotFound';

test('404 page has a working Return to Home link', async () => {
  render(
    <MemoryRouter initialEntries={['/invalid']}>
      <Routes>
        <Route path="/" element={<div>Home Page</div>} />
        <Route path="*" element={<PageNotFound />} />
      </Routes>
    </MemoryRouter>
  );

  // Confirm 404 text appears
  expect(screen.getByText(/404/i)).toBeInTheDocument();

  // Simulate user clicking "Return to Home"
  const homeLink = screen.getByRole('link', { name: /return to home/i });
  await userEvent.click(homeLink);

  // Expect to land on home page
  expect(screen.getByText(/home page/i)).toBeInTheDocument();
});
