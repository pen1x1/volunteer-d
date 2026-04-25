import api from './axios'

export const getTasks = async (params = {}) => {
  const { data } = await api.get('/tasks', { params })
  return data
}

export const getTaskById = async (id) => {
  const { data } = await api.get(`/tasks/${id}`)
  return data
}

export const acceptTask = async (id, payload) => {
  const { data } = await api.put(`/tasks/${id}/accept`, payload)
  return data
}

export const assignTaskVolunteers = async (id, payload) => {
  const { data } = await api.put(`/tasks/${id}/assign`, payload)
  return data
}

export const updateTaskStatus = async (id, payload) => {
  const { data } = await api.put(`/tasks/${id}/status`, payload)
  return data
}
