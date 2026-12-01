import { fireEvent, render, screen } from '@testing-library/react';
import CompareCars from './CompareCars';
import { compareCars, getCars } from '../services/carAPI';

jest.mock('../services/carAPI');

const cars = [
  { _id: 'a1', car_name: 'Swift', brand: 'Maruti Suzuki', year: 2019 },
  { _id: 'b2', car_name: 'Swift', brand: 'Maruti Suzuki', year: 2024 },
];

test('compares two cars with the same name by their ids', async () => {
  getCars.mockResolvedValue({ cars });
  compareCars.mockResolvedValue({ message: 'Swift (Maruti Suzuki, 2024) is better than Swift (Maruti Suzuki, 2019)', winner_id: 'b2' });
  render(<CompareCars />);

  await screen.findAllByText('Swift (Maruti Suzuki, 2019)');
  const [first, second] = screen.getAllByRole('combobox');
  fireEvent.change(first, { target: { value: 'a1' } });
  fireEvent.change(second, { target: { value: 'b2' } });
  fireEvent.click(screen.getByRole('button', { name: 'Compare' }));

  expect(await screen.findByText(/is better than/)).toBeInTheDocument();
  expect(compareCars).toHaveBeenCalledWith('a1', 'b2');
});
