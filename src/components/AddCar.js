import React from "react";
import { addCar } from "../services/carAPI";
import CarForm from "./CarForm";

function AddCar({ onCarAdded }) {
  const handleSubmit = async (payload) => {
    const data = await addCar(payload);
    if (onCarAdded) onCarAdded();
    return data.message || "Car added successfully!";
  };

  return (
    <div className="glass-panel animate-fade-in dashboard-section">
      <div className="header" style={{ marginBottom: "24px", textAlign: "left" }}>
        <h2 style={{ fontSize: "2rem" }}>Add New Car</h2>
        <p>Enter the vehicle details to calculate its performance score.</p>
      </div>

      <CarForm submitLabel="Add Car" busyLabel="Adding..." onSubmit={handleSubmit} resetOnSuccess />
    </div>
  );
}

export default AddCar;
