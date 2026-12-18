const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
const TOKEN_KEY = "intocareer_token";

function getAccessToken(): string | undefined {
  if (typeof window === "undefined") return undefined;
  return window.localStorage.getItem(TOKEN_KEY) || undefined;
}

export async function apiFetch<T>(
  path: string,
  options: RequestInit = {},
  token?: string
): Promise<T> {
  const headers = new Headers(options.headers);
  if (!(options.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }
  const accessToken = token ?? getAccessToken();
  if (accessToken) {
    headers.set("Authorization", `Bearer ${accessToken}`);
  }

  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    const message = Array.isArray(err.detail)
      ? err.detail.map((d: { msg?: string }) => d.msg || JSON.stringify(d)).join(", ")
      : typeof err.detail === "string"
        ? err.detail
        : "Request failed";
    throw new Error(message);
  }
  if (res.status === 204) return undefined as T;
  return res.json();
}

/** Browser API client for authenticated IntoCareer pages. */
export const api = {
  request<T>(path: string, options: RequestInit = {}): Promise<T> {
    return apiFetch<T>(path, options, getAccessToken());
  },
};
