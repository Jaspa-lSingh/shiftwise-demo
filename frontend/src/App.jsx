import React from "react";
import { Routes, Route, useLocation } from "react-router-dom";
import NavBar from "./Components/NavBar";
import EmployeeLogin from "./Pages/Pages/EmployeeLogin";
import AdminLogin from "./Pages/Pages/AdminLogin";
import Signup from "./Pages/Pages/Signup";
import Footer from "./Components/Footer";
import AdminRoutes from "./routes/AdminRoutes";
import EmployeeRoutes from "./Pages/Employee/EmployeeRoutes";
import FeaturesPage from "./Pages/Pages/FeaturesPage"; 
import DemoLogin from "./demo/DemoLogin";
import DemoBanner from "./demo/DemoBanner";
import { DEMO_MODE } from "./demo/demo";

function App() {
  const location = useLocation();
  const isAdmin = location.pathname.startsWith("/admin");
  const isEmployee = location.pathname.startsWith("/Employee");

  return (
    <>
      {(!isAdmin && !isEmployee) && <NavBar />}
      <div className="pt-16">
        <Routes>
          {/* Add FeaturesPage route */}
          <Route path="/" element={<FeaturesPage />} />
          <Route path="/features" element={<FeaturesPage />} />
          
          {/* Existing routes */}
          <Route path="/login/employee" element={DEMO_MODE ? <DemoLogin /> : <EmployeeLogin />} />
          <Route path="/login/admin" element={DEMO_MODE ? <DemoLogin /> : <AdminLogin />} />
          <Route path="/admin/login" element={DEMO_MODE ? <DemoLogin /> : <AdminLogin />} />
          <Route path="/admin/*" element={<AdminRoutes />} />
          <Route path="/signup" element={DEMO_MODE ? <DemoLogin /> : <Signup />} />
          <Route path="/Employee/*" element={<EmployeeRoutes />} />
        </Routes>
      </div>
      {(!isAdmin && !isEmployee) && <Footer />}
      {DEMO_MODE && <DemoBanner />}
    </>
  );
}

export default App;