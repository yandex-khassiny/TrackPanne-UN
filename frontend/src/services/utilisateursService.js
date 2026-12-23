import api from './api.js'

export async function ensureCsrfCookie() {
  const { data } = await api.get('/utilisateurs/auth/csrf/')
  return data
}

export async function login(email, password) {
  await ensureCsrfCookie()
  const { data } = await api.post('/utilisateurs/auth/login/', { email, password })
  return data
}

export async function logout() {
  await ensureCsrfCookie()
  const { data } = await api.post('/utilisateurs/auth/logout/')
  return data
}

export async function fetchMe() {
  const { data } = await api.get('/utilisateurs/comptes/me/')
  return data
}

export async function fetchMyContexts() {
  const { data } = await api.get('/utilisateurs/comptes/me/contextes/')
  return data
}

export async function fetchProfilsAutorises() {
  const { data } = await api.get('/utilisateurs/comptes/profils-autorises/')
  return data
}

export async function rechercherUtilisateurExistant(email) {
  const { data } = await api.post('/utilisateurs/comptes/rechercher-existant/', { email })
  return data
}

export async function creerCompteAvecAffectation(payload) {
  const { data } = await api.post('/utilisateurs/comptes/creer-avec-affectation/', payload)
  return data
}

export async function rattacherUtilisateurExistant(payload) {
  const { data } = await api.post('/utilisateurs/comptes/rattacher/', payload)
  return data
}

export async function fetchDashboard(structureId = '') {
  const params = structureId ? { structure_id: structureId } : {}
  const { data } = await api.get('/utilisateurs/dashboard/', { params })
  return data
}

export async function fetchUtilisateurs() {
  const { data } = await api.get('/utilisateurs/comptes/')
  return data
}
