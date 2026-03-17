import { Navigate } from "react-router-dom";
import { useAuth } from "@/contexts/AuthContext";

const Index = () => {
  const { isAuthenticated } = useAuth();
  // Always go to dashboard (bypass login)
  return <Navigate to="/dashboard" replace />;
};

export default Index;
