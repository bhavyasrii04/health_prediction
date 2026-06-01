import { useEffect } from "react";
import { Route, Routes } from "react-router-dom";
import ApiStatusBanner from "./components/ApiStatusBanner";
import Navbar from "./components/Navbar";
import { ToastProvider } from "./context/ToastContext";
import AddPatient from "./pages/AddPatient";
import Dashboard from "./pages/Dashboard";
import EditPatient from "./pages/EditPatient";

export default function App() {
  useEffect(() => {
    import("bootstrap/dist/js/bootstrap.bundle.min.js");
  }, []);

  return (
    <ToastProvider>
      <div className="app-shell d-flex flex-column min-vh-100">
        <ApiStatusBanner />
        <Navbar />
        <main className="flex-grow-1 py-4">
          <div className="container">
            <Routes>
              <Route path="/" element={<Dashboard />} />
              <Route path="/patients/add" element={<AddPatient />} />
              <Route path="/patients/:id/edit" element={<EditPatient />} />
            </Routes>
          </div>
        </main>
        <footer className="py-3 border-top bg-white mt-auto">
          <div className="container text-center text-muted small">
            Health Prediction · Educational use only
          </div>
        </footer>
      </div>
    </ToastProvider>
  );
}
