import { fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import ViewCars from './ViewCars';
import { getCars, updateCar } from '../services/carAPI';

jest.mock('../services/carAPI');

const swift = {
  _id: 'car1', car_name: 'Swift', brand: 'Maruti Suzuki', vehicle_type: 'Hatchback',
  engine_type: 'Petrol', engine_cc: 1197, horsepower: 81, torque: 112, mileage: 24.8,
  price: 649000, transmission: 'Manual', year: 2024, performance_score: 70.31,
};

afterEach(() => jest.resetAllMocks());

test('shows an error instead of an empty garage when loading fails', async () => {
  getCars.mockRejectedValue(new Error("Can't reach the RevRank server. Is the backend running?"));
  render(<ViewCars />);
  expect(await screen.findByText(/Can't reach the RevRank server/)).toBeInTheDocument();
  expect(screen.queryByText(/No cars found/)).not.toBeInTheDocument();
});

test('edit opens a form pre-filled with the car and saves the new score', async () => {
  getCars.mockResolvedValue({ cars: [swift] });
  updateCar.mockResolvedValue({
    message: 'car updated successfully :)',
    car: { ...swift, horsepower: 120, performance_score: 85.91 },
  });
  render(<ViewCars />);

  fireEvent.click(await screen.findByRole('button', { name: 'Edit' }));
  const dialog = screen.getByRole('dialog', { name: 'Edit Swift' });
  expect(within(dialog).getByLabelText('Car Name')).toHaveValue('Swift');
  expect(within(dialog).getByLabelText('Horsepower')).toHaveValue(81);
  expect(within(dialog).getByLabelText('Vehicle Type')).toHaveValue('Hatchback');

  fireEvent.change(within(dialog).getByLabelText('Horsepower'), { target: { value: '120' } });
  fireEvent.click(within(dialog).getByRole('button', { name: 'Save Changes' }));

  await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument());
  expect(updateCar).toHaveBeenCalledWith('car1', expect.objectContaining({ horsepower: 120, year: 2024, car_name: 'Swift' }));
  expect(screen.getByText('86')).toBeInTheDocument(); // card shows the rounded new score
});

test('a rejected edit keeps the dialog open with the API message', async () => {
  getCars.mockResolvedValue({ cars: [swift] });
  updateCar.mockRejectedValue(new Error('Horsepower must be positive'));
  render(<ViewCars />);

  fireEvent.click(await screen.findByRole('button', { name: 'Edit' }));
  fireEvent.click(screen.getByRole('button', { name: 'Save Changes' }));

  expect(await screen.findByText('Horsepower must be positive')).toBeInTheDocument();
  expect(screen.getByRole('dialog')).toBeInTheDocument();
});

test('cancel closes the edit dialog without saving', async () => {
  getCars.mockResolvedValue({ cars: [swift] });
  render(<ViewCars />);

  fireEvent.click(await screen.findByRole('button', { name: 'Edit' }));
  fireEvent.click(screen.getByRole('button', { name: 'Close' }));

  expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
  expect(updateCar).not.toHaveBeenCalled();
});
