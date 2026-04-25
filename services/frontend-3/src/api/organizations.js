import api from './axios'

export const getOrganizations = async () => {
  const { data } = await api.get('/organizations')
  return data
}

export const getOrganization = async (id) => {
  const { data } = await api.get(`/organizations/${id}`)
  return data
}

export const createOrganization = async (payload) => {
  const { data } = await api.post('/organizations', payload)
  return data
}

export const updateOrganization = async (id, payload) => {
  const { data } = await api.put(`/organizations/${id}`, payload)
  return data
}

export const deleteOrganization = async (id) => api.delete(`/organizations/${id}`)
