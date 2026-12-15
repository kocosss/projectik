const API_URL = "http://127.0.0.1:8000";

export const storage = {
  getToken: () => localStorage.getItem("token"),
  getUsername: () => localStorage.getItem("username"),
  getSessionId: () => localStorage.getItem("session_id"),
  saveAuth: (token, username) => {
    localStorage.setItem("token", token);
    localStorage.setItem("username", username);
  },
  saveSession: (id) => localStorage.setItem("session_id", id),
  clear: () => localStorage.clear(),
};

async function apiRequest(path, options = {}) {
  const token = storage.getToken();
  const headers = {
    "Content-Type": "application/json",
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
  };

  const response = await fetch(`${API_URL}${path}`, { ...options, headers });
  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw new Error(data.detail || "Ошибка при обращении к серверу");
  }
  return data;
}

export const api = {
  register: (username, password) =>
    apiRequest("/auth/register", {
      method: "POST",
      body: JSON.stringify({ username, password }),
    }),

  login: (username, password) =>
    apiRequest("/auth/login", {
      method: "POST",
      body: JSON.stringify({ username, password }),
    }),

  createSession: () => apiRequest("/chat/session", { method: "POST" }),

  sendMessage: (session_id, text) =>
    apiRequest("/chat/message", {
      method: "POST",
      body: JSON.stringify({ session_id: Number(session_id), text }),
    }),

  getHistory: (session_id) => apiRequest(`/chat/history/${session_id}`),
};
