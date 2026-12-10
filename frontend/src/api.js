// One helper for every API call (shared by all pages).
//
// The URL is always relative (/api/v1/...). On a laptop the Vite proxy forwards it to
// FastAPI; on VM1 Nginx forwards it to VM2. So the frontend never needs VM2's address,
// and because everything is the same origin the login cookie is sent automatically.
// The cookie is HttpOnly, so JavaScript can never read it: use GET /auth/me to find
// out who is logged in.

export class ApiError extends Error {
  constructor(message, status) {
    super(message)
    this.status = status // 0 = no connection, 401 = not logged in, 403 = not allowed, ...
  }
}

export async function api(path, method = 'GET', body = null) {
  const options = { method: method, headers: {}, credentials: 'same-origin' }
  if (body !== null) {
    options.headers['Content-Type'] = 'application/json'
    options.body = JSON.stringify(body)
  }

  let response
  try {
    response = await fetch('/api/v1' + path, options)
  } catch (e) {
    throw new ApiError('Cannot reach the server. Is the backend running?', 0)
  }

  // Every backend answer looks like {"success": ..., "data": ..., "error": ...}.
  // A 502 page from Nginx is not JSON, so reading it can fail.
  let result = null
  try {
    result = await response.json()
  } catch (e) {
    result = null
  }

  if (!response.ok || result === null || !result.success) {
    let message = 'Request failed (' + response.status + ')'
    if (result !== null && result.error) {
      message = result.error.message
      // 400 from a form: show the first field problem too
      if (result.error.details && result.error.details.length > 0) {
        const first = result.error.details[0]
        message = message + ': ' + first.field + ' - ' + first.message
      }
    }
    throw new ApiError(message, response.status)
  }

  return result.data
}
