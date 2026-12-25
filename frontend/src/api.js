// Every call to the backend goes through api().
// - Relative URL (/api/v1/...): Vite (dev) or Nginx (VMs) forwards it to FastAPI.
// - credentials: 'include' sends the HttpOnly login cookie. JavaScript never sees the token.
// - The backend always answers { success, message, data }; api() returns data or throws ApiError.

export class ApiError extends Error {
  constructor(message, status, details = null) {
    super(message)
    this.status = status
    this.details = Array.isArray(details) ? details : [] // e.g. ["price: Input should be ..."]
  }
}

let onSessionExpired = () => {}

// main.js registers what to do when a logged-in request comes back 401.
export function setSessionExpiredHandler(handler) {
  onSessionExpired = handler
}

export async function api(path, { method = 'GET', body } = {}) {
  const options = { method, credentials: 'include', headers: {} }
  if (body !== undefined) {
    options.headers['Content-Type'] = 'application/json'
    options.body = JSON.stringify(body)
  }

  let response
  try {
    response = await fetch(`/api/v1${path}`, options)
  } catch {
    throw new ApiError('Cannot reach the server. Is the backend running?', 0)
  }

  let json = null
  try {
    json = await response.json()
  } catch {
    // not JSON (for example an Nginx error page)
  }

  if (!response.ok) {
    if (response.status === 401 && !path.startsWith('/auth/')) onSessionExpired()
    if (response.status === 429) {
      // sent by Nginx (login rate limit), so there is no JSON message
      throw new ApiError('Too many login attempts. Please wait a minute and try again.', 429)
    }
    throw new ApiError(json?.message || `Request failed (${response.status})`, response.status, json?.data)
  }
  return json?.data
}
