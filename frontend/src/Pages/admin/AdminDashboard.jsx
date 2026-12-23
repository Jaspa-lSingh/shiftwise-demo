import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { BarChart, Bar, Cell, XAxis, YAxis, Tooltip, ResponsiveContainer } from "recharts";
import { FiUsers, FiClock, FiDollarSign, FiAlertOctagon, FiPlus, FiActivity, FiBriefcase, FiServer, FiCalendar, FiMessageSquare } from "react-icons/fi";
import { motion } from "framer-motion";
import { userAPI, shiftAPI, adminInquiryAPI, adminLeaveAPI } from "../../api/api";

const COLORS = ["#3B82F6", "#10B981", "#F59E0B"];

const SOURCES = [
  { key: "users", label: "Users", load: userAPI.getAdminUsers },
  { key: "shifts", label: "Shifts", load: shiftAPI.getShifts },
  { key: "inquiries", label: "Inquiries", load: adminInquiryAPI.getAll },
  { key: "leaves", label: "Leave requests", load: adminLeaveAPI.getAll },
];

// Local date as YYYY-MM-DD, the format the API uses for shift dates
const todayString = () => {
  const now = new Date();
  const month = String(now.getMonth() + 1).padStart(2, "0");
  const day = String(now.getDate()).padStart(2, "0");
  return `${now.getFullYear()}-${month}-${day}`;
};

const shiftPeriod = (startTime) => {
  const hour = Number(startTime.split(":")[0]);
  if (hour >= 5 && hour < 12) return "Morning";
  if (hour >= 12 && hour < 17) return "Afternoon";
  return "Night";
};

const buildActivity = (inquiries, leaves) =>
  [
    ...inquiries.map((inquiry) => ({
      id: `inquiry-${inquiry.id}`,
      type: "inquiry",
      user: inquiry.employee_name || inquiry.employee_email,
      action: `submitted an inquiry: ${inquiry.subject}`,
      createdAt: inquiry.created_at,
    })),
    ...leaves.map((leave) => ({
      id: `leave-${leave.id}`,
      type: "leave",
      user: leave.employee_email,
      action: `requested leave for the ${leave.shift_time} shift on ${leave.shift_date} (${leave.status})`,
      createdAt: leave.created_at,
    })),
  ]
    .sort((a, b) => new Date(b.createdAt || 0) - new Date(a.createdAt || 0))
    .slice(0, 5);

const AdminDashboard = () => {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(true);
  const [sessionExpired, setSessionExpired] = useState(false);
  // One entry per source: an array when it loaded, null when the request failed
  const [data, setData] = useState({ users: null, shifts: null, inquiries: null, leaves: null });

  useEffect(() => {
    let cancelled = false;

    const load = async () => {
      // allSettled: one failing endpoint must not blank the whole dashboard
      const results = await Promise.allSettled(SOURCES.map((source) => source.load()));
      if (cancelled) return;

      const next = {};
      results.forEach((result, index) => {
        const { key } = SOURCES[index];
        const loaded = result.status === "fulfilled" && Array.isArray(result.value.data);
        next[key] = loaded ? result.value.data : null;
        if (!loaded) console.error(`Dashboard: failed to load ${key}`, result.reason);
      });
      setSessionExpired(results.some((result) => result.reason?.response?.status === 401));
      setData(next);
      setLoading(false);
    };

    load();
    return () => {
      cancelled = true;
    };
  }, []);

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  if (sessionExpired) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="bg-white shadow-lg rounded-xl p-6 text-center space-y-4">
          <p className="text-gray-700">Your session has expired. Please log in again.</p>
          <button
            onClick={() => navigate("/login/admin")}
            className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700"
          >
            Log in
          </button>
        </div>
      </div>
    );
  }

  const employees = data.users?.filter((user) => user.role_display === "Employee");
  const activeEmployees = employees?.filter((user) => user.status_display === "Active");
  const today = todayString();
  const upcomingShifts = data.shifts?.filter((shift) => shift.date >= today && shift.status !== "cancelled");
  const pendingShifts = upcomingShifts?.filter((shift) => shift.status === "pending");
  const shiftDistribution = ["Morning", "Afternoon", "Night"].map((name) => ({
    name,
    shifts: (upcomingShifts || []).filter((shift) => shiftPeriod(shift.start_time) === name).length,
  }));
  const recentActivity = buildActivity(data.inquiries || [], data.leaves || []);
  const activityFailed = !data.inquiries && !data.leaves;

  return (
    <div className="space-y-6 p-6 bg-gray-50 min-h-screen">
      {/* Header */}
      <div className="flex justify-between items-center">
        <motion.h1
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          className="text-3xl font-bold flex items-center gap-2"
        >
          <FiActivity className="text-blue-600" />
          Workforce Dashboard
        </motion.h1>
        <div className="flex gap-4">
          <button
            onClick={() => navigate("/admin/manage-shifts")}
            className="bg-blue-600 text-white px-4 py-2 rounded-lg flex items-center gap-2 hover:bg-blue-700"
          >
            <FiPlus /> New Shift
          </button>
        </div>
      </div>

      {/* Analytics Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
        <motion.div
          whileHover={{ y: -5 }}
          className="bg-white shadow-lg rounded-xl p-4 border-l-4 border-blue-500"
        >
          <div className="text-gray-500 flex items-center gap-2"><FiUsers /> Total Employees</div>
          <div className="text-2xl font-bold mt-2">{employees?.length ?? "---"}</div>
          <div className="text-sm text-gray-500 mt-1">{activeEmployees?.length ?? "---"} active</div>
        </motion.div>

        <motion.div
          whileHover={{ y: -5 }}
          className="bg-white shadow-lg rounded-xl p-4 border-l-4 border-green-500"
        >
          <div className="text-gray-500 flex items-center gap-2"><FiClock /> Upcoming Shifts</div>
          <div className="text-2xl font-bold mt-2">{upcomingShifts?.length ?? "---"}</div>
          <div className="text-sm text-gray-500 mt-1">{pendingShifts?.length ?? "---"} pending confirmation</div>
        </motion.div>

        <motion.div
          whileHover={{ y: -5 }}
          className="bg-white shadow-lg rounded-xl p-4 border-l-4 border-purple-500"
        >
          <div className="text-gray-500 flex items-center gap-2"><FiDollarSign /> Payroll Due</div>
          <div className="text-2xl font-bold mt-2">---</div>
          <div className="text-sm text-gray-500 mt-1">Not available yet</div>
        </motion.div>

        <motion.div
          whileHover={{ y: -5 }}
          className="bg-white shadow-lg rounded-xl p-4 border-l-4 border-red-500"
        >
          <div className="text-gray-500 flex items-center gap-2"><FiAlertOctagon /> Overtime</div>
          <div className="text-2xl font-bold mt-2">---</div>
          <div className="text-sm text-gray-500 mt-1">Not available yet</div>
        </motion.div>
      </div>

      {/* Charts Section */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          className="bg-white shadow-lg rounded-xl p-6"
        >
          <h2 className="text-xl font-bold mb-4 flex items-center gap-2">
            <FiClock /> Upcoming Shift Distribution
          </h2>
          <div className="h-64">
            {upcomingShifts?.length ? (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={shiftDistribution}>
                  <XAxis dataKey="name" tickLine={false} />
                  <YAxis allowDecimals={false} width={30} tickLine={false} axisLine={false} />
                  <Tooltip cursor={{ fill: "#F3F4F6" }} />
                  <Bar dataKey="shifts" name="Shifts" radius={[4, 4, 0, 0]}>
                    {shiftDistribution.map((entry, index) => (
                      <Cell key={entry.name} fill={COLORS[index]} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-full flex items-center justify-center text-gray-500">
                {upcomingShifts ? "No upcoming shifts scheduled" : "Could not load shifts"}
              </div>
            )}
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          className="bg-white shadow-lg rounded-xl p-6"
        >
          <h2 className="text-xl font-bold mb-4 flex items-center gap-2">
            <FiBriefcase /> Labor Cost Breakdown
          </h2>
          {/* TODO: chart real costs once the payroll API provides them */}
          <div className="h-64 flex items-center justify-center text-gray-500">
            No labor cost data available yet
          </div>
        </motion.div>
      </div>

      {/* Recent Activity and System Health */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 bg-white shadow-lg rounded-xl p-6">
          <h2 className="text-xl font-bold mb-4 flex items-center gap-2">
            <FiActivity /> Recent Activity
          </h2>
          <div className="space-y-4">
            {recentActivity.length === 0 && (
              <p className="text-gray-500">{activityFailed ? "Could not load recent activity" : "No recent activity"}</p>
            )}
            {recentActivity.map((activity) => (
              <div key={activity.id} className="flex items-start gap-4 p-3 bg-gray-50 rounded-lg">
                <div
                  className={`w-8 h-8 shrink-0 rounded-full flex items-center justify-center ${
                    activity.type === "inquiry" ? "bg-blue-100 text-blue-600" : "bg-green-100 text-green-600"
                  }`}
                >
                  {activity.type === "inquiry" ? <FiMessageSquare /> : <FiCalendar />}
                </div>
                <div className="min-w-0">
                  <div className="font-semibold break-words">{activity.user}</div>
                  <div className="text-gray-600 break-words">{activity.action}</div>
                  {activity.createdAt && (
                    <div className="text-sm text-gray-500">{new Date(activity.createdAt).toLocaleString()}</div>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="bg-white shadow-lg rounded-xl p-6">
          <h2 className="text-xl font-bold mb-4 flex items-center gap-2">
            <FiServer /> System Health
          </h2>
          <div className="space-y-4">
            {SOURCES.map(({ key, label }) => (
              <div key={key} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <div className="font-medium">{label}</div>
                <div className="flex items-center gap-2">
                  <div className={`w-2 h-2 rounded-full ${data[key] ? "bg-green-500" : "bg-red-500"}`} />
                  <span className="text-sm text-gray-500">{data[key] ? "operational" : "unavailable"}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};

export default AdminDashboard;
