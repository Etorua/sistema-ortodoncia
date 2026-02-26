import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { useAuth } from './context/AuthContext';
import { CircularProgress, Box } from '@mui/material';

// Layout
import Layout from './components/common/Layout/Layout';

// Pages - Auth
import Login from './pages/auth/Login';
import ForgotPassword from './pages/auth/ForgotPassword';

// Pages - Main
import Dashboard from './pages/dashboard/Dashboard';
import PatientsList from './pages/patients/PatientsList';
import PatientDetail from './pages/patients/PatientDetail';
import Calendar from './pages/appointments/Calendar';
import AppointmentsList from './pages/appointments/AppointmentsList';
import MedicalRecords from './pages/medical/MedicalRecords';
import TreatmentPlan from './pages/medical/TreatmentPlan';
import Billing from './pages/financial/Billing';
import Invoices from './pages/financial/Invoices';
import Reports from './pages/financial/Reports';
import InventoryList from './pages/inventory/InventoryList';
import StockAlerts from './pages/inventory/StockAlerts';
import Campaigns from './pages/communications/Campaigns';
import Profile from './pages/settings/Profile';

// Components
import ProtectedRoute from './components/common/ProtectedRoute';

const App: React.FC = () => {
  const { user, loading } = useAuth();

  if (loading) {
    return (
      <Box
        display="flex"
        justifyContent="center"
        alignItems="center"
        minHeight="100vh"
      >
        <CircularProgress />
      </Box>
    );
  }

  return (
    <Routes>
      {/* Rutas públicas */}
      <Route path="/login" element={user ? <Navigate to="/dashboard" /> : <Login />} />
      <Route path="/forgot-password" element={<ForgotPassword />} />
      
      {/* Rutas protegidas */}
      <Route
        path="/*"
        element={
          <ProtectedRoute>
            <Layout>
              <Routes>
                {/* Dashboard */}
                <Route path="/dashboard" element={<Dashboard />} />
                
                {/* Pacientes */}
                <Route path="/patients" element={<PatientsList />} />
                <Route path="/patients/:id" element={<PatientDetail />} />
                
                {/* Citas */}
                <Route path="/appointments/calendar" element={<Calendar />} />
                <Route path="/appointments/list" element={<AppointmentsList />} />
                
                {/* Historiales médicos */}
                <Route path="/medical/records" element={<MedicalRecords />} />
                <Route path="/medical/treatment-plan/:patientId" element={<TreatmentPlan />} />
                
                {/* Financiero */}
                <Route path="/financial/billing" element={<Billing />} />
                <Route path="/financial/invoices" element={<Invoices />} />
                <Route path="/financial/reports" element={<Reports />} />
                
                {/* Inventario */}
                <Route path="/inventory/list" element={<InventoryList />} />
                <Route path="/inventory/alerts" element={<StockAlerts />} />
                
                {/* Comunicaciones */}
                <Route path="/communications/campaigns" element={<Campaigns />} />
                
                {/* Configuraciones */}
                <Route path="/settings/profile" element={<Profile />} />
                
                {/* Redirección por defecto */}
                <Route path="/" element={<Navigate to="/dashboard" />} />
                <Route path="*" element={<Navigate to="/dashboard" />} />
              </Routes>
            </Layout>
          </ProtectedRoute>
        }
      />
    </Routes>
  );
};

export default App;