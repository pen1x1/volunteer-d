export const getApiErrorMessage = (error, fallback = 'Произошла ошибка запроса.') => {
  const data = error?.response?.data
  if (!data) return error?.message || fallback

  if (typeof data === 'string') return data

  if (typeof data.message === 'string') return data.message

  if (typeof data.detail === 'string') return data.detail

  if (Array.isArray(data.detail)) {
    return data.detail.map((d) => d?.msg || JSON.stringify(d)).join('; ')
  }

  if (Array.isArray(data.details)) {
    return data.details.map((d) => d?.msg || JSON.stringify(d)).join('; ')
  }

  return fallback
}
