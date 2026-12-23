import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { demoLogin } from "./demo";

const ROLES = [
  { role: "admin", label: "View as admin", style: "bg-blue-600 text-white hover:bg-blue-700" },
  { role: "employee", label: "View as employee", style: "bg-white text-gray-800 border border-gray-300 hover:bg-gray-50" },
];

const DemoButtons = () => {
  const navigate = useNavigate();
  const [loadingRole, setLoadingRole] = useState(null);
  const [slow, setSlow] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!loadingRole) return undefined;
    const timer = setTimeout(() => setSlow(true), 3000);
    return () => {
      clearTimeout(timer);
      setSlow(false);
    };
  }, [loadingRole]);

  const open = async (role) => {
    setLoadingRole(role);
    setError("");
    try {
      navigate(await demoLogin(role));
    } catch (err) {
      console.error("Demo login failed", err);
      setError("The demo server didn't respond. Please try again in a minute.");
      setLoadingRole(null);
    }
  };

  return (
    <div>
      <div className="flex flex-wrap gap-4">
        {ROLES.map(({ role, label, style }) => (
          <button
            key={role}
            type="button"
            onClick={() => open(role)}
            disabled={loadingRole !== null}
            className={`px-8 py-3 rounded-lg font-medium transition-colors disabled:opacity-60 ${style}`}
          >
            {loadingRole === role ? "Opening..." : label}
          </button>
        ))}
      </div>
      <p className={`mt-4 text-sm ${error ? "text-red-600" : "text-gray-600"}`} role="status">
        {error ||
          (slow
            ? "Waking up the free server. This can take about a minute."
            : "No sign-up needed. All people and data are made up.")}
      </p>
    </div>
  );
};

export default DemoButtons;
