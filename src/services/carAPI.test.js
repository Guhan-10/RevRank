const API_URL = 'https://api.example.com';

const respond = (status, body) =>
  Promise.resolve({ ok: status >= 200 && status < 300, status, json: () => Promise.resolve(body) });

describe('carAPI', () => {
  let carAPI;

  beforeEach(() => {
    jest.resetModules();
    process.env.REACT_APP_API_URL = `${API_URL}/`;
    carAPI = require('./carAPI');
    global.fetch = jest.fn(() => respond(200, { cars: [] }));
  });

  afterEach(() => {
    delete process.env.REACT_APP_API_URL;
    delete global.fetch;
  });

  test('calls the API URL from REACT_APP_API_URL, without a double slash', async () => {
    await carAPI.getCars();
    expect(global.fetch.mock.calls[0][0]).toBe(`${API_URL}/cars`);
  });

  test('never falls back to a hard-coded localhost URL', async () => {
    await carAPI.getTopCars();
    expect(global.fetch.mock.calls[0][0]).not.toMatch(/127\.0\.0\.1|localhost/);
  });

  test('resolves with the JSON body on success', async () => {
    global.fetch.mockImplementation(() => respond(201, { message: 'ok', car: { _id: '1' } }));
    await expect(carAPI.addCar({})).resolves.toEqual({ message: 'ok', car: { _id: '1' } });
  });

  test('throws the API error message on a 4xx/5xx response', async () => {
    global.fetch.mockImplementation(() => respond(400, { error: 'Missing field: price' }));
    await expect(carAPI.addCar({})).rejects.toThrow('Missing field: price');
  });

  test('throws a status message when the error body is not JSON', async () => {
    global.fetch.mockImplementation(() =>
      Promise.resolve({ ok: false, status: 502, json: () => Promise.reject(new Error('not json')) }));
    await expect(carAPI.getCars()).rejects.toThrow('Request failed (502)');
  });

  test('compares two cars by id with a GET request', async () => {
    await carAPI.compareCars('a1', 'b2');
    expect(global.fetch.mock.calls[0][0]).toBe(`${API_URL}/car-compare/a1/b2`);
    expect(global.fetch.mock.calls[0][1]).toBeUndefined();
  });

  test('throws a readable message when the server is unreachable', async () => {
    global.fetch.mockImplementation(() => Promise.reject(new TypeError('Failed to fetch')));
    await expect(carAPI.getCars()).rejects.toThrow("Can't reach the RevRank server");
  });
});
