import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { GeneralLayout } from '../layouts/GeneralLayout';
import { AprendizLayout } from '../layouts/AprendizLayout';
import { InstructorLayout } from '../layouts/InstructorLayout';
import { LoginPage } from '../pages/auth/LoginPage';
import { RegisterPage } from '../pages/auth/RegistroPage';
import { AprendizDashboard } from '../pages/aprendiz/AprendizDashboard';
import { InstructorDashboard } from '../pages/instructor/InstructorDashboard';


export const AppRouter = () => {
  return (
    <BrowserRouter>
      <Routes>
        {/* Rutas públicas con GeneralLayout */}
        <Route element={<GeneralLayout />}>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/registro" element={<RegisterPage />} />
        </Route>

        {/* Rutas para Aprendiz */}
        
            <Route path="/aprendiz" element={<AprendizLayout />}>
                <Route index element={<AprendizDashboard />} />
            </Route>
     

        {/* Rutas  para Instructor */}
        <Route path="/instructor" element={<InstructorLayout />}>
                <Route index element={<InstructorDashboard />} />
        </Route>
     

        {/* Redirección por defecto */}
        <Route path="*" element={<Navigate to="/login" replace />} />
      </Routes>
    </BrowserRouter>
  );
};