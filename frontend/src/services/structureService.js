import api from './api.js'

export async function fetchStructures() {
  const { data } = await api.get('/structure/structures/')
  return data
}

export async function fetchAffectations() {
  const { data } = await api.get('/structure/affectations/')
  return data
}

export async function cloturerAffectation(affectationId, motifRetrait = '') {
  const { data } = await api.post(`/structure/affectations/${affectationId}/cloturer/`, {
    motif_retrait: motifRetrait,
  })
  return data
}

export async function fetchLocaux() {
  const { data } = await api.get('/structure/locaux/')
  return data
}

export async function fetchEquipements() {
  const { data } = await api.get('/structure/equipements/')
  return data
}
