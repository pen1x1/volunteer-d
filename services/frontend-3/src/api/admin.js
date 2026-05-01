import api from './axios'

export const getAdminUsers = async (params = {}) => {
  const { data } = await api.get('/admin/users', { params })
  return data
}

export const updateAdminUser = async (id, payload) => {
  const { data } = await api.put(`/admin/users/${id}`, payload)
  return data
}

export const resetUserPassword = async (id, payload) =>
  api.post(`/admin/users/${id}/reset-password`, payload)

export const getAdminStats = async () => {
  const { data } = await api.get('/admin/stats')
  return data
}
