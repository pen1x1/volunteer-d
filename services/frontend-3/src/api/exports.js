import api from './axios'

const getFile = async (url, params = {}) => {
  const response = await api.get(url, {
    params,
    responseType: 'blob',
  })
  return response
}

export const exportAdminStatsPdf = async () => getFile('/exports/admin/stats.pdf')
export const exportAdminStatsXlsx = async () => getFile('/exports/admin/stats.xlsx')
export const exportComplaintsPdf = async (params = {}) => getFile('/exports/complaints.pdf', params)
export const exportComplaintsXlsx = async (params = {}) => getFile('/exports/complaints.xlsx', params)
export const exportTasksPdf = async (params = {}) => getFile('/exports/tasks.pdf', params)
export const exportTasksXlsx = async (params = {}) => getFile('/exports/tasks.xlsx', params)
