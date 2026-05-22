import { useEffect, useState } from 'react'
import { getMySubscription } from '../api/billing'
import { ROLES } from '../constants/roles'
import { useAuthStore } from '../store/authStore'

export const EXPORT_SUBSCRIPTION_HINT =
  'Для выгрузок PDF и Excel нужна активная подписка организации. Оформите её в профиле.'

export const useExportAccess = () => {
  const { user } = useAuthStore()
  const [canExport, setCanExport] = useState(false)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (!user) {
      setCanExport(false)
      setLoading(false)
      return undefined
    }

    if (user.role === ROLES.ADMIN) {
      setCanExport(true)
      setLoading(false)
      return undefined
    }

    if (user.role !== ROLES.MODERATOR || !user.org_id) {
      setCanExport(false)
      setLoading(false)
      return undefined
    }

    let cancelled = false
    setLoading(true)

    getMySubscription(user.org_id)
      .then((data) => {
        if (!cancelled) setCanExport(data?.status === 'active')
      })
      .catch(() => {
        if (!cancelled) setCanExport(false)
      })
      .finally(() => {
        if (!cancelled) setLoading(false)
      })

    return () => {
      cancelled = true
    }
  }, [user?.role, user?.org_id])

  return { canExport, loading }
}
