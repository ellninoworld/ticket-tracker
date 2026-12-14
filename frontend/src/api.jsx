const API_URL = (import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000").replace(/\/$/, "");
const TOKEN_KEY = "ticket_tracker_token";

export const getToken = () => localStorage.getItem(TOKEN_KEY);
export const setToken = (token) => localStorage.setItem(TOKEN_KEY, token);
export const clearToken = () => localStorage.removeItem(TOKEN_KEY);

// One helper that every API call uses. It adds the login token and turns
// server errors into normal JavaScript errors with a readable message.
async function request(path, { method = "GET", body } = {}) {
  const headers = {};
  if (body) headers["Content-Type"] = "application/json";
  const token = getToken();
  if (token) headers.Authorization = `Bearer ${token}`;

  const response = await fetch(`${API_URL}${path}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });

  if (!response.ok) {
    let message = `Request failed (${response.status})`;
    try {
      const data = await response.json();
      if (typeof data.detail === "string") {
        message = data.detail;
      } else if (Array.isArray(data.detail)) {
        message = data.detail.map((item) => item.msg).join(", ");
      }
    } catch {
      // The response had no JSON body. Keep the default message.
    }
    const error = new Error(message);
    error.status = response.status;
    throw error;
  }
  return response.json();
}

export async function login(email, password) {
  const data = await request("/auth/login", { method: "POST", body: { email, password } });
  setToken(data.access_token);
}

export const register = (name, email, password) =>
  request("/auth/register", { method: "POST", body: { name, email, password } });

export const getMe = () => request("/auth/me");

export function listTickets(filters = {}) {
  const params = new URLSearchParams();
  Object.entries(filters).forEach(([key, value]) => {
    if (value) params.set(key, value);
  });
  const query = params.toString();
  return request(`/tickets${query ? `?${query}` : ""}`);
}

export const createTicket = (data) => request("/tickets", { method: "POST", body: data });

export const getTicket = (id) => request(`/tickets/${id}`);

export const updateTicket = (id, data) =>
  request(`/tickets/${id}`, { method: "PATCH", body: data });

export const addComment = (id, body) =>
  request(`/tickets/${id}/comments`, { method: "POST", body: { body } });