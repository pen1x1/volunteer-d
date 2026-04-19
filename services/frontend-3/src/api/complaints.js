import api from './axios'

export const getComplaints = async (params = {}) => {
  const { data } = await api.get('/complaints', { params })
  return data
}

export const createComplaint = async (payload) => {
  const { data } = await api.post('/complaints', payload)
  return data
}

export const updateComplaintStatus = async (id, payload) => {
  const { data } = await api.put(`/complaints/${id}/status`, payload)
  return data
}

export const moderateComplaint = async (id, payload) => {
  const { data } = await api.post(`/complaints/${id}/moderate`, payload)
  return data
}
