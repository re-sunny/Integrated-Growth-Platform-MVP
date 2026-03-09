const apiBase = 'http://localhost:8000/api'

export async function fetchJson(path, options) {
  const response = await fetch(`${apiBase}${path}`, options)
  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`)
  }
  return response.json()
}
