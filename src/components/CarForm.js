import React, { useState } from "react";

const EMPTY_CAR = {
  car_name: "",
  brand: "",
  vehicle_type: "",
  engine_type: "",
  engine_cc: "",
  horsepower: "",
  torque: "",
  mileage: "",
  price: "",
  transmission: "",
  year: "",
};

const NUMBER_FIELDS = ["engine_cc", "horsepower", "torque", "mileage", "price", "year"];

// Next year's models are on sale before the year starts; the API allows the same.
export const maxYear = () => new Date().getFullYear() + 1;

// Form inputs hold strings; pick the editable fields from a saved car.
const toFormValues = (car) =>
  Object.fromEntries(Object.keys(EMPTY_CAR).map((k) => [k, car?.[k] == null ? "" : String(car[k])]));

const toPayload = (form) => {
  const payload = { ...form };
  NUMBER_FIELDS.forEach((k) => { payload[k] = Number(form[k]); });
  return payload;
};

// Shared by Add Car and Edit Car. onSubmit gets the payload and resolves with the
// success message to show, or throws an Error whose message is shown instead.
function CarForm({ car, submitLabel, busyLabel, onSubmit, resetOnSuccess = false }) {
  const [form, setForm] = useState(() => toFormValues(car));
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState({ text: "", type: "" });

  const handleChange = (e) => {
    setForm({
      ...form,
      [e.target.name]: e.target.value
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setMessage({ text: "", type: "" });

    try {
      const text = await onSubmit(toPayload(form));
      setMessage({ text, type: "success" });
      if (resetOnSuccess) setForm(toFormValues(null));
    } catch (err) {
      setMessage({ text: err.message, type: "error" });
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      {message.text && (
        <div style={{
          padding: "16px",
          marginBottom: "24px",
          borderRadius: "var(--border-radius-sm)",
          backgroundColor: message.type === "error" ? "rgba(239, 68, 68, 0.1)" : "rgba(16, 185, 129, 0.1)",
          color: message.type === "error" ? "var(--danger)" : "var(--success)",
          border: `1px solid ${message.type === "error" ? "rgba(239, 68, 68, 0.3)" : "rgba(16, 185, 129, 0.3)"}`
        }}>
          {message.text}
        </div>
      )}

      <form onSubmit={handleSubmit}>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(250px, 1fr))", gap: "16px" }}>
          <div className="form-group">
            <label htmlFor="car_name">Car Name</label>
            <input id="car_name" name="car_name" placeholder="e.g. Mustang GT" value={form.car_name} onChange={handleChange} required />
          </div>
          <div className="form-group">
            <label htmlFor="brand">Brand</label>
            <input id="brand" name="brand" placeholder="e.g. Ford" value={form.brand} onChange={handleChange} required />
          </div>
          <div className="form-group">
            <label htmlFor="vehicle_type">Vehicle Type</label>
            <select id="vehicle_type" name="vehicle_type" value={form.vehicle_type} onChange={handleChange} required>
              <option value="">Select Type</option>
              <option value="Sedan">Sedan</option>
              <option value="SUV">SUV</option>
              <option value="Hatchback">Hatchback</option>
              <option value="Coupe">Coupe</option>
              <option value="Truck">Truck</option>
              <option value="Wagon">Wagon</option>
            </select>
          </div>
          <div className="form-group">
            <label htmlFor="engine_type">Engine Type</label>
            <select id="engine_type" name="engine_type" value={form.engine_type} onChange={handleChange} required>
              <option value="">Select Engine</option>
              <option value="Petrol">Petrol</option>
              <option value="Diesel">Diesel</option>
              <option value="Electric">Electric</option>
              <option value="Hybrid">Hybrid</option>
            </select>
          </div>
          <div className="form-group">
            <label htmlFor="engine_cc">Engine CC</label>
            <input id="engine_cc" type="number" name="engine_cc" placeholder="e.g. 5000" value={form.engine_cc} onChange={handleChange} required min="1" />
          </div>
          <div className="form-group">
            <label htmlFor="horsepower">Horsepower</label>
            <input id="horsepower" type="number" name="horsepower" placeholder="e.g. 450" value={form.horsepower} onChange={handleChange} required min="1" />
          </div>
          <div className="form-group">
            <label htmlFor="torque">Torque (Nm)</label>
            <input id="torque" type="number" name="torque" placeholder="e.g. 550" value={form.torque} onChange={handleChange} required min="1" />
          </div>
          <div className="form-group">
            <label htmlFor="mileage">Mileage (kmpl)</label>
            <input id="mileage" type="number" step="0.1" name="mileage" placeholder="e.g. 10.5" value={form.mileage} onChange={handleChange} required min="0" />
          </div>
          <div className="form-group">
            <label htmlFor="transmission">Transmission</label>
            <select id="transmission" name="transmission" value={form.transmission} onChange={handleChange} required>
              <option value="">Select Transmission</option>
              <option value="Manual">Manual</option>
              <option value="Automatic">Automatic</option>
            </select>
          </div>
          <div className="form-group">
            <label htmlFor="year">Year</label>
            <input id="year" type="number" name="year" placeholder="e.g. 2024" value={form.year} onChange={handleChange} required min="1886" max={maxYear()} />
          </div>
          <div className="form-group">
            <label htmlFor="price">Price ($)</label>
            <input id="price" type="number" name="price" placeholder="e.g. 55000" value={form.price} onChange={handleChange} required min="1" />
          </div>
        </div>

        <div style={{ marginTop: "24px", display: "flex", justifyContent: "flex-end" }}>
          <button type="submit" className="btn btn-primary" disabled={loading} style={{ padding: "12px 40px" }}>
            {loading ? busyLabel : submitLabel}
          </button>
        </div>
      </form>
    </>
  );
}

export default CarForm;
