import api from './axios'

export const getMySubscription = async (orgId) => {
  const { data } = await api.get('/billing/subscription/me', {
    params: orgId ? { org_id: orgId } : undefined,
  })
  return data
}

export const createCheckout = async (orgId) => {
  const { data } = await api.post('/billing/checkout', {
    org_id: orgId ?? null,
  })
  return data
}
