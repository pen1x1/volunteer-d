import { zodResolver } from '@hookform/resolvers/zod'
import { Alert, Button, Card, Form, Input, Select, Typography } from 'antd'
import { useEffect, useMemo, useState } from 'react'
import { Controller, useForm } from 'react-hook-form'
import { Link, useNavigate } from 'react-router-dom'
import { z } from 'zod'
import { getOrganizations } from '../api/organizations'
import { registerRequest } from '../api/auth'
import { useAuthStore } from '../store/authStore'
import { getApiErrorMessage } from '../utils/errors'

const schema = z.object({
  email: z.string().email('Введите корректный email'),
  password: z.string().min(8, 'Минимум 8 символов'),
  role_name: z.enum(['user', 'volunteer']),
  org_id: z.number().int().positive().nullable(),
})

const RegisterPage = () => {
  const navigate = useNavigate()
  const setSession = useAuthStore((state) => state.setSession)
  const [organizations, setOrganizations] = useState([])
  const [organizationsError, setOrganizationsError] = useState('')

  const {
    handleSubmit,
    control,
    watch,
    formState: { errors, isSubmitting },
    setError,
  } = useForm({
    resolver: zodResolver(schema),
    defaultValues: {
      email: '',
      password: '',
      role_name: 'user',
      org_id: null,
    },
  })

  const role = watch('role_name')

  useEffect(() => {
    const loadOrganizations = async () => {
      try {
        const data = await getOrganizations()
        setOrganizations(data)
        setOrganizationsError('')
      } catch {
        setOrganizations([])
        setOrganizationsError('Не удалось загрузить список организаций. Попробуйте обновить страницу.')
      }
    }
    loadOrganizations()
  }, [])

  const orgOptions = useMemo(
    () => organizations.map((org) => ({ value: org.id, label: org.name })),
    [organizations],
  )

  const onSubmit = async (values) => {
    try {
      const payload = {
        ...values,
        org_id: values.org_id || null,
      }
      const data = await registerRequest(payload)
      setSession({
        user: data.user,
        accessToken: data.access_token,
        refreshToken: data.refresh_token,
      })
      navigate('/map', { replace: true })
    } catch (error) {
      setError('root', { message: getApiErrorMessage(error, 'Не удалось зарегистрироваться.') })
    }
  }

  return (
    <Card title="Регистрация" style={{ maxWidth: 520, marginInline: 'auto' }}>
      <Form layout="vertical" onFinish={handleSubmit(onSubmit)}>
        {errors.root ? <Alert type="error" message={errors.root.message} style={{ marginBottom: 16 }} /> : null}
        <Form.Item label="Email" validateStatus={errors.email ? 'error' : ''} help={errors.email?.message}>
          <Controller name="email" control={control} render={({ field }) => <Input {...field} />} />
        </Form.Item>
        <Form.Item label="Пароль" validateStatus={errors.password ? 'error' : ''} help={errors.password?.message}>
          <Controller name="password" control={control} render={({ field }) => <Input.Password {...field} />} />
        </Form.Item>
        <Form.Item label="Роль">
          <Controller
            name="role_name"
            control={control}
            render={({ field }) => (
              <Select
                value={field.value}
                onChange={field.onChange}
                options={[
                  { value: 'user', label: 'Житель' },
                  { value: 'volunteer', label: 'Волонтер' },
                ]}
              />
            )}
          />
        </Form.Item>
        {role === 'volunteer' ? (
          <>
            {organizationsError ? <Alert type="warning" showIcon message={organizationsError} style={{ marginBottom: 12 }} /> : null}
            <Form.Item label="Организация">
              <Controller
                name="org_id"
                control={control}
                render={({ field }) => (
                  <Select
                    allowClear
                    value={field.value}
                    options={orgOptions}
                    placeholder="Выберите организацию"
                    onChange={(value) => field.onChange(value ?? null)}
                    notFoundContent={organizationsError ? 'Список недоступен' : undefined}
                  />
                )}
              />
            </Form.Item>
          </>
        ) : null}
        <Button type="primary" htmlType="submit" block loading={isSubmitting}>
          Зарегистрироваться
        </Button>
      </Form>
      <Typography.Paragraph style={{ marginTop: 12, marginBottom: 0 }}>
        Уже есть аккаунт? <Link to="/login">Войти</Link>
      </Typography.Paragraph>
    </Card>
  )
}

export default RegisterPage
