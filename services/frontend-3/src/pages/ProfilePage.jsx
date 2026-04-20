import { ReloadOutlined } from '@ant-design/icons'
import { Alert, Avatar, Button, Card, Result, Space, Tag, Typography, message } from 'antd'
import { useEffect, useMemo, useState } from 'react'
import { getMeRequest } from '../api/auth'
import { createCheckout, getMySubscription } from '../api/billing'
import { getOrganization } from '../api/organizations'
import { useAuthStore } from '../store/authStore'
import { getApiErrorMessage } from '../utils/errors'

const roleLabels = {
  admin: 'Администратор',
  moderator: 'Модератор',
  volunteer: 'Волонтёр',
  user: 'Житель',
  guest: 'Гость',
}

const roleColors = {
  admin: 'red',
  moderator: 'orange',
  volunteer: 'green',
  user: 'blue',
  guest: 'default',
}

const ProfilePage = () => {
  const { user, setUser } = useAuthStore()
  const [loading, setLoading] = useState(false)
  const [billingLoading, setBillingLoading] = useState(false)
  const [subscription, setSubscription] = useState(null)
  const [subscriptionError, setSubscriptionError] = useState('')
  const [organizationName, setOrganizationName] = useState('')

  const canManageSubscription = useMemo(
    () => Boolean(user?.org_id && ['moderator', 'admin'].includes(user?.role)),
    [user?.org_id, user?.role],
  )

  const handleRefresh = async () => {
    try {
      setLoading(true)
      const data = await getMeRequest()
      setUser(data)
      message.success('Профиль обновлён')
    } catch {
      message.error('Не удалось получить профиль')
    } finally {
      setLoading(false)
    }
  }

  const loadSubscription = async () => {
    if (!canManageSubscription) return
    try {
      setSubscriptionError('')
      const data = await getMySubscription(user.org_id)
      setSubscription(data)
    } catch (error) {
      setSubscriptionError(getApiErrorMessage(error, 'Не удалось получить статус подписки'))
    }
  }

  const loadOrganization = async () => {
    if (!user?.org_id) {
      setOrganizationName('')
      return
    }
    try {
      const organization = await getOrganization(user.org_id)
      setOrganizationName(organization?.name || '')
    } catch {
      setOrganizationName('')
    }
  }

  useEffect(() => {
    void loadSubscription()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [canManageSubscription, user?.org_id])

  useEffect(() => {
    void loadOrganization()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [user?.org_id])

  const handleCheckout = async () => {
    try {
      setBillingLoading(true)
      const data = await createCheckout(user?.org_id)
      if (!data?.confirmation_url) {
        message.error('Не удалось получить ссылку на оплату')
        return
      }
      window.location.href = data.confirmation_url
    } catch (error) {
      message.error(getApiErrorMessage(error, 'Не удалось создать платеж'))
    } finally {
      setBillingLoading(false)
    }
  }

  if (!user) {
    return (
      <Result
        status="warning"
        title="Профиль временно недоступен"
        subTitle="Не удалось загрузить данные пользователя. Попробуйте обновить профиль."
        extra={
          <Button type="primary" icon={<ReloadOutlined />} onClick={handleRefresh} loading={loading}>
            Повторить
          </Button>
        }
      />
    )
  }

  const displayName = user.full_name?.trim() || user.email

  const hasActiveSubscription = subscription?.status === 'active'

  const profileFields = [
    { key: 'full_name', label: 'ФИО', value: user.full_name || '—' },
    { key: 'email', label: 'Email', value: user.email },
    {
      key: 'role',
      label: 'Роль',
      value: <Tag color={roleColors[user.role] || 'default'}>{roleLabels[user.role] || user.role}</Tag>,
    },
    { key: 'organization', label: 'Организация', value: organizationName || '—' },
  ]

  return (
    <Card style={{ maxWidth: 760, marginInline: 'auto', overflow: 'hidden' }} styles={{ body: { padding: 24 } }}>
      <div
        style={{
          alignItems: 'center',
          background: 'linear-gradient(135deg, #2d7a4f 0%, #52c41a 100%)',
          borderRadius: 12,
          color: '#fff',
          display: 'flex',
          flexDirection: 'column',
          marginBottom: 24,
          padding: '20px 12px',
        }}
      >
        <Avatar size={80} style={{ backgroundColor: '#ffffff', color: '#2d7a4f', fontSize: 28, fontWeight: 700 }}>
          {displayName.charAt(0).toUpperCase()}
        </Avatar>
        <Typography.Title level={4} style={{ color: '#fff', margin: '14px 0 0' }}>
          {displayName}
        </Typography.Title>
        <Typography.Text style={{ color: '#fff', opacity: 0.85 }}>{user.email}</Typography.Text>
      </div>

      <div className="profile-info-panel">
        {profileFields.map((field) => (
          <div key={field.key} className="profile-info-row">
            <Typography.Text type="secondary" className="profile-info-label">
              {field.label}
            </Typography.Text>
            <div className="profile-info-value">{field.value}</div>
          </div>
        ))}
      </div>
      {canManageSubscription ? (
        <Card
          title="Подписка организации"
          size="small"
          style={{ marginTop: 16 }}
          extra={
            <Button onClick={loadSubscription} loading={loading}>
              Обновить статус
            </Button>
          }
        >
          <Alert
            type="info"
            showIcon
            style={{ marginBottom: 12 }}
            message="Что дает подписка"
            description={
              <div>
                <div>- доступ к бизнес-выгрузкам в PDF и Excel (задачи, жалобы, статистика);</div>
                <div>- централизованная отчетность для руководителя организации.</div>
              </div>
            }
          />
          {subscriptionError ? <Alert type="error" message={subscriptionError} style={{ marginBottom: 12 }} /> : null}
          <Space direction="vertical" size={6}>
            <Typography.Text>
              Статус:{' '}
              <Tag color={subscription?.status === 'active' ? 'green' : 'orange'}>
                {subscription?.status || 'неизвестно'}
              </Tag>
            </Typography.Text>
            <Typography.Text type="secondary">
              Действует до:{' '}
              {subscription?.expires_at ? new Date(subscription.expires_at).toLocaleString('ru-RU') : '—'}
            </Typography.Text>
            <Button
              type="primary"
              onClick={handleCheckout}
              loading={billingLoading}
              disabled={hasActiveSubscription}
            >
              Оплатить подписку
            </Button>
          </Space>
        </Card>
      ) : null}
      <div style={{ marginTop: 18 }}>
        <Button type="primary" icon={<ReloadOutlined />} onClick={handleRefresh} loading={loading}>
          Обновить профиль
        </Button>
      </div>
    </Card>
  )
}

export default ProfilePage
