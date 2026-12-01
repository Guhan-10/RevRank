import React, { useEffect, useState } from "react";
import { getCars, deleteCar } from "../services/carAPI";
import CarCard from "../components/CarCard";
import EditCar from "../components/EditCar";

function ViewCars({ refreshKey }) {
    const [cars, setCars] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");
    const [editing, setEditing] = useState(null);

    const fetchCars = () => {
        setLoading(true);
        getCars()
            .then(data => {
                setCars(data.cars || []);
                setError("");
                setLoading(false);
            })
            .catch(err => {
                setError(err.message);
                setLoading(false);
            });
    };

    useEffect(() => {
        fetchCars();
    }, [refreshKey]);

    const handleDelete = async (carId) => {
        try {
            await deleteCar(carId);
            fetchCars();
        } catch (err) {
            setError(`Couldn't delete the car: ${err.message}`);
        }
    };

    // Swap in the saved car (with its new score) without reloading the whole list.
    const handleSaved = (saved) => {
        setCars(current => current.map(car => (car._id === saved._id ? saved : car)));
        setEditing(null);
    };

    if (loading) return <div style={{ textAlign: "center", padding: "40px" }}>Loading Database...</div>;

    return (
        <div className="dashboard-section animate-fade-in" style={{ animationDelay: "0.2s" }}>
            <div className="header" style={{ marginBottom: "24px", textAlign: "left" }}>
                <h2 style={{ fontSize: "2rem" }}>Vehicle Directory</h2>
                <p>Complete directory of all analyzed vehicles.</p>
            </div>

            {error && <div className="alert-banner alert-error">{error}</div>}

            {cars.length === 0 ? (
                !error &&
                <div className="glass-panel" style={{ textAlign: "center" }}>
                    <p>No cars found. Add some cars to get started!</p>
                </div>
            ) : (
                <div className="cars-grid">
                    {cars.map(car => (
                        <CarCard
                            key={car._id}
                            car={car}
                            onDelete={handleDelete}
                            onEdit={setEditing}
                        />
                    ))}
                </div>
            )}

            {editing && (
                <EditCar car={editing} onClose={() => setEditing(null)} onSaved={handleSaved} />
            )}
        </div>
    );
}

export default ViewCars;