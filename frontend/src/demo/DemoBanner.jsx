import { useEffect, useState } from "react";
import { BLOCKED_EVENT } from "./demo";

const DemoBanner = () => {
  const [blocked, setBlocked] = useState(false);

  useEffect(() => {
    let timer;
    const onBlocked = () => {
      setBlocked(true);
      clearTimeout(timer);
      timer = setTimeout(() => setBlocked(false), 5000);
    };
    window.addEventListener(BLOCKED_EVENT, onBlocked);
    return () => {
      window.removeEventListener(BLOCKED_EVENT, onBlocked);
      clearTimeout(timer);
    };
  }, []);

  return (
    <div
      role="status"
      className={`fixed bottom-4 right-4 z-[60] px-4 py-2 rounded-lg shadow-lg text-sm font-medium text-white ${
        blocked ? "bg-red-600" : "bg-gray-900"
      }`}
    >
      {blocked ? "This is a read-only demo, so changes aren't saved" : "Read-only demo · made-up data"}
    </div>
  );
};

export default DemoBanner;
