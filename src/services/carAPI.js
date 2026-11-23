// Set per environment: .env.development for local, .env.production for the GitHub Pages build.
const BASE_URL = (process.env.REACT_APP_API_URL || "").replace(/\/+$/, "");

// Every call resolves with the JSON body, or throws an Error whose message
// is safe to show the user (the API's {"error": ...} text when it sent one).
const request = async (path, options) => {
    let res;
    try {
        res = await fetch(`${BASE_URL}${path}`, options);
    } catch (err) {
        throw new Error("Can't reach the RevRank server. Is the backend running?");
    }
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
        throw new Error(data.error || `Request failed (${res.status})`);
    }
    return data;
};

const jsonBody = (method, body) => ({
    method,
    headers: {
        "Content-Type": "application/json"
    },
    body: JSON.stringify(body)
});

export const getCars = () => request("/cars");

export const getTopCars = () => request("/top-cars");

export const addCar = (car) => request("/add-car", jsonBody("POST", car));

export const updateCar = (carId, car) => request(`/update-car/${carId}`, jsonBody("PUT", car));

export const deleteCar = (carId) => request(`/delete-car/${carId}`, { method: "DELETE" });

export const compareCars = (car1, car2) =>
    request(`/car-compare/${car1}/${car2}`, { method: "POST" });
