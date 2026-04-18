import { zodResolver } from '@hookform/resolvers/zod'
import { Alert, Button, Card, Form, Input, Typography } from 'antd'
import { Controller, useForm } from 'react-hook-form'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import { z } from 'zod'
import { loginRequest } from '../api/auth'
import { useAuthStore } from '../store/authStore'
import { getApiErrorMessage } from '../utils/errors'

const schema = z.object({
  email: z.string().email('Введите корректный email'),
  password: z.string().min(1, 'Введите пароль'),
})

const LoginPage = () => {
  const navigate = useNavigate()
  const location = useLocation()
  const setSession = useAuthStore((state) => state.setSession)
  const redirectTo = location.state?.from || '/map'

  const roleRedirect = (role) => {
    switch (role) {
      case 'admin':
        return '/admin/stats'
      case 'moderator':
        return '/moderation'
      case 'volunteer':
        return '/tasks'
      default:
        return redirectTo
    }
  }

  const {
    handleSubmit,
    control,
    formState: { errors, isSubmitting },
    setError,
  } = useForm({
    resolver: zodResolver(schema),
    defaultValues: {
      email: '',
      password: '',
    },
  })

  const onSubmit = async (values) => {
    try {
      const data = await loginRequest(values)
      setSession({
        user: data.user,
        accessToken: data.access_token,
        refreshToken: data.refresh_token,
      })
      navigate(roleRedirect(data.user?.role), { replace: true })
    } catch (error) {
      setError('root', { message: getApiErrorMessage(error, 'Неверные учетные данные.') })
    }
  }

  return (
    <Card title="Вход" style={{ maxWidth: 420, marginInline: 'auto' }}>
      <Form layout="vertical" onFinish={handleSubmit(onSubmit)}>
        {errors.root ? <Alert type="error" message={errors.root.message} style={{ marginBottom: 16 }} /> : null}
        <Form.Item label="Email" validateStatus={errors.email ? 'error' : ''} help={errors.email?.message}>
          <Controller name="email" control={control} render={({ field }) => <Input {...field} />} />
        </Form.Item>
        <Form.Item label="Пароль" validateStatus={errors.password ? 'error' : ''} help={errors.password?.message}>
          <Controller name="password" control={control} render={({ field }) => <Input.Password {...field} />} />
        </Form.Item>
        <Button type="primary" htmlType="submit" block loading={isSubmitting}>
          Войти
        </Button>
      </Form>
      <Typography.Paragraph style={{ marginTop: 12, marginBottom: 0 }}>
        Нет аккаунта? <Link to="/register">Зарегистрироваться</Link>
      </Typography.Paragraph>
    </Card>
  )
}

export default LoginPage
