import axios from "axios";
import api from "../api/api";

export const DEMO_MODE = import.meta.env.VITE_DEMO_MODE === "true";
export const BLOCKED_EVENT = "demo-change-blocked";

const API_URL = import.meta.env.VITE_BACKEND_URL;

// Tell the banner whenever the read-only demo rejects a change
export const setUpDemo = () => {
  if (!DEMO_MODE) return;
  const onError = (error) => {
    if (error.response?.data?.demo) window.dispatchEvent(new Event(BLOCKED_EVENT));
    return Promise.reject(error);
  };
  axios.interceptors.response.use(undefined, onError);
  api.interceptors.response.use(undefined, onError);
  // Free hosting sleeps when idle, so start waking the server right away
  fetch(`${API_URL}/`).catch(() => {});
};

export const demoLogin = async (role) => {
  const { data } = await axios.post(`${API_URL}/api/demo/login/`, { role }, { timeout: 120000 });
  localStorage.setItem(`${role}AccessToken`, data.access);
  localStorage.setItem(`${role}RefreshToken`, data.refresh);
  return role === "admin" ? "/admin/dashboard" : "/Employee/dashboard";
};
