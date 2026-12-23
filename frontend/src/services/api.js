import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api'

let activeContextHeaders = {
  role: '',
  structureId: '',
}

export function setApiActiveContext(roleCode = '', structureId = '') {
  activeContextHeaders = {
    role: roleCode || '',
    structureId: structureId ? String(structureId) : '',
  }
}

function getCookie(name) {
  if (typeof document === 'undefined') {
    return ''
  }
  const match = document.cookie
    .split('; ')
    .find((row) => row.startsWith(`${name}=`))
  return match ? decodeURIComponent(match.split('=')[1]) : ''
}

const api = axios.create({
  baseURL: API_BASE_URL,
  withCredentials: true,
  headers: {
    'Content-Type': 'application/json',
  },
})

api.interceptors.request.use((config) => {
  const method = (config.method || 'get').toLowerCase()
  if (['post', 'put', 'patch', 'delete'].includes(method)) {
    const csrfToken = getCookie('csrftoken')
    if (csrfToken) {
      config.headers['X-CSRFToken'] = csrfToken
    }
  }
  if (activeContextHeaders.role) {
    config.headers['X-Active-Role'] = activeContextHeaders.role
  }
  if (activeContextHeaders.structureId) {
    config.headers['X-Active-Structure'] = activeContextHeaders.structureId
  }
  return config
})

export default api
