import api from './api.js'

export async function fetchPannes() {
  const { data } = await api.get('/signalements/pannes/')
  return data
}

export async function fetchCategories() {
  const { data } = await api.get('/signalements/categories/')
  return data
}

export async function fetchNotifications() {
  const { data } = await api.get('/signalements/notifications/')
  return data
}

export async function marquerNotificationLue(notificationId) {
  const { data } = await api.post(`/signalements/notifications/${notificationId}/marquer_lue/`)
  return data
}
