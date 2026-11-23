import { render, screen } from '@testing-library/react';
import ViewCars from './ViewCars';
import { getCars } from '../services/carAPI';

jest.mock('../services/carAPI');

test('shows an error instead of an empty garage when loading fails', async () => {
  getCars.mockRejectedValue(new Error("Can't reach the RevRank server. Is the backend running?"));
  render(<ViewCars />);
  expect(await screen.findByText(/Can't reach the RevRank server/)).toBeInTheDocument();
  expect(screen.queryByText(/No cars found/)).not.toBeInTheDocument();
});
