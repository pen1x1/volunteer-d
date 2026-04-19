import api from './axios'

export const getObjects = async () => {
  const { data } = await api.get('/objects')
  return data
}

export const getObjectById = async (id) => {
  const { data } = await api.get(`/objects/${id}`)
  return data
}

export const createObject = async (payload) => {
  const { data } = await api.post('/objects', payload)
  return data
}

export const updateObject = async (id, payload) => {
  const { data } = await api.put(`/objects/${id}`, payload)
  return data
}

export const deleteObject = async (id) => api.delete(`/objects/${id}`)
