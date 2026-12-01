import React, { useEffect } from "react";
import { createPortal } from "react-dom";
import { updateCar } from "../services/carAPI";
import CarForm from "./CarForm";

// Dialog over the Garage with the car's current specs filled in. Rendered into
// <body> because the animated Garage section would otherwise trap position: fixed.
function EditCar({ car, onClose, onSaved }) {
  useEffect(() => {
    const closeOnEscape = (e) => { if (e.key === "Escape") onClose(); };
    document.addEventListener("keydown", closeOnEscape);
    return () => document.removeEventListener("keydown", closeOnEscape);
  }, [onClose]);

  const handleSubmit = async (payload) => {
    const data = await updateCar(car._id, payload);
    onSaved(data.car);
    return data.message;
  };

  return createPortal(
    <div className="modal-overlay" onClick={onClose}>
      <div
        className="modal glass-panel animate-fade-in"
        role="dialog"
        aria-modal="true"
        aria-labelledby="edit-car-title"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="modal-header">
          <div>
            <h2 id="edit-car-title" style={{ fontSize: "1.6rem" }}>Edit {car.car_name}</h2>
            <p>Saving recalculates the performance score.</p>
          </div>
          <button className="btn btn-ghost" onClick={onClose} aria-label="Close">✕</button>
        </div>

        <CarForm car={car} submitLabel="Save Changes" busyLabel="Saving..." onSubmit={handleSubmit} />
      </div>
    </div>,
    document.body
  );
}

export default EditCar;
