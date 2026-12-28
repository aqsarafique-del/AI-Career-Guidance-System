import axios from "axios";
import { formatApiError } from "../utils/errorFormatter";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api",
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

api.interceptors.response.use(
  (res) => res,
  (err) => {
    const { status } = err.response || {};

    // On 401, clear the session and redirect to login (once, to avoid loops).
    if (status === 401) {
      localStorage.removeItem("token");
      if (window.location.pathname !== "/login") {
        window.location.href = "/login";
      }
    }

    // Attach a normalized, friendly error to the rejected promise so
    // components can render it without duplicating status-code logic.
    if (err.response) {
      err.friendlyError = formatApiError(err);
    } else {
      err.friendlyError = formatApiError(err);
    }

    return Promise.reject(err);
  }
);

export default api;
