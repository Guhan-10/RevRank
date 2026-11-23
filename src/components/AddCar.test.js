import { fireEvent, render, screen } from '@testing-library/react';
import AddCar from './AddCar';
import { addCar } from '../services/carAPI';

jest.mock('../services/carAPI');

const submit = () => fireEvent.submit(screen.getByRole('button', { name: /add car/i }).closest('form'));

test('shows the API error message when adding fails', async () => {
  addCar.mockRejectedValue(new Error('Price must be greater than 0'));
  render(<AddCar />);
  submit();
  expect(await screen.findByText('Price must be greater than 0')).toBeInTheDocument();
});

test('shows the success message when the car is added', async () => {
  addCar.mockResolvedValue({ message: 'car added successfully :)', car: {} });
  render(<AddCar />);
  submit();
  expect(await screen.findByText('car added successfully :)')).toBeInTheDocument();
});
