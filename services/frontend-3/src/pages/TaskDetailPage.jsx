import { zodResolver } from '@hookform/resolvers/zod'
import { Alert, Button, Card, Descriptions, Empty, Form, Grid, Modal, Result, Select, Space, Spin, Typography, message } from 'antd'
import { useEffect, useMemo, useState } from 'react'
import { Controller, useForm } from 'react-hook-form'
import { useParams } from 'react-router-dom'
import { z } from 'zod'
import { getAdminUsers } from '../api/admin'
import { getOrganizations } from '../api/organizations'
import { acceptTask, assignTaskVolunteers, getTaskById, updateTaskStatus } from '../api/tasks'
import { TaskStatusTag, taskStatusOptions } from '../components/StatusTag'
import { useAuthStore } from '../store/authStore'
import { getApiErrorMessage } from '../utils/errors'

const acceptSchema = z.object({
  org_id: z.number().int().positive('Выберите организацию'),
})

const assignSchema = z.object({
  user_ids: z.array(z.number().int().positive()).min(1, 'Нужен хотя бы один волонтер'),
})

const statusSchema = z.object({
  status: z.enum(['new', 'accepted', 'in_progress', 'done', 'cancelled']),
})

const TaskDetailPage = () => {
  const { id } = useParams()
  const { user } = useAuthStore()
  const [task, setTask] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [organizations, setOrganizations] = useState([])
  const [volunteerOptions, setVolunteerOptions] = useState([])
  const [organizationsError, setOrganizationsError] = useState('')
  const [volunteersError, setVolunteersError] = useState('')
  const screens = Grid.useBreakpoint()
  const isMobile = !screens.md

  const canAcceptOrAssign = ['moderator', 'admin'].includes(user?.role)
  const canUpdateStatus = ['volunteer', 'moderator', 'admin'].includes(user?.role)

  const acceptForm = useForm({
    resolver: zodResolver(acceptSchema),
    defaultValues: { org_id: undefined },
  })
  const assignForm = useForm({
    resolver: zodResolver(assignSchema),
    defaultValues: { user_ids: [] },
  })
  const statusForm = useForm({
    resolver: zodResolver(statusSchema),
    defaultValues: { status: 'new' },
  })

  const loadTask = async () => {
    try {
      setLoading(true)
      setError('')
      const data = await getTaskById(id)
      setTask(data)
      statusForm.reset({ status: data.status })
    } catch (err) {
      setError(getApiErrorMessage(err, 'Не удалось получить задачу.'))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    void loadTask()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id])

  useEffect(() => {
    const loadAuxiliary = async () => {
      try {
        const orgData = await getOrganizations()
        setOrganizations(orgData)
        setOrganizationsError('')
      } catch {
        setOrganizations([])
        setOrganizationsError('Не удалось загрузить организации. Повторите позже.')
      }

      if (user?.role === 'admin') {
        try {
          const data = await getAdminUsers({ limit: 100 })
          const volunteers = (data.items || data || [])
            .filter((item) => item.role_name === 'volunteer')
            .map((item) => ({ value: item.id, label: `${item.email} (#${item.id})` }))
          setVolunteerOptions(volunteers)
          setVolunteersError('')
        } catch {
          setVolunteerOptions([])
          setVolunteersError('Не удалось загрузить список волонтеров. Можно ввести ID вручную.')
        }
      }
    }
    loadAuxiliary()
  }, [user?.role])

  const organizationOptions = useMemo(
    () => organizations.map((org) => ({ value: org.id, label: org.name })),
    [organizations],
  )

  const assignedVolunteersText = useMemo(() => {
    const volunteers = task?.volunteers || []
    if (!volunteers.length) return 'Нет'
    return volunteers
      .map((volunteer) => volunteer.full_name?.trim() || volunteer.email || `ID ${volunteer.user_id}`)
      .join(', ')
  }, [task?.volunteers])

  const submitAccept = async (values) => {
    try {
      await acceptTask(id, values)
      message.success('Задача принята организацией.')
      await loadTask()
    } catch (err) {
      acceptForm.setError('root', { message: getApiErrorMessage(err, 'Не удалось принять задачу.') })
    }
  }

  const withConfirm = (title, content, handler) => (values) => {
    Modal.confirm({
      title,
      content,
      okText: 'Подтвердить',
      cancelText: 'Отмена',
      onOk: async () => {
        await handler(values)
      },
    })
  }

  const submitAssign = async (values) => {
    try {
      await assignTaskVolunteers(id, values)
      message.success('Волонтеры назначены.')
      await loadTask()
    } catch (err) {
      assignForm.setError('root', { message: getApiErrorMessage(err, 'Не удалось назначить волонтеров.') })
    }
  }

  const submitStatus = async (values) => {
    try {
      await updateTaskStatus(id, values)
      message.success('Статус обновлен.')
      await loadTask()
    } catch (err) {
      statusForm.setError('root', { message: getApiErrorMessage(err, 'Не удалось обновить статус.') })
    }
  }

  if (loading) {
    return <Spin size="large" fullscreen tip="Загрузка задачи..." />
  }

  if (error && !task) {
    return (
      <Result
        status="error"
        title="Не удалось загрузить задачу"
        subTitle={error}
        extra={
          <Button type="primary" onClick={() => loadTask()}>
            Повторить
          </Button>
        }
      />
    )
  }

  if (!task) {
    return <Empty description={error || 'Задача не найдена'} />
  }

  return (
    <Space direction="vertical" style={{ width: '100%' }} size={16}>
      <Card title={`Задача #${task.id}`}>
        <Descriptions column={1}>
          <Descriptions.Item label="Название">{task.title}</Descriptions.Item>
          <Descriptions.Item label="Статус">
            <TaskStatusTag status={task.status} />
          </Descriptions.Item>
          <Descriptions.Item label="Организация">{task.org_id ?? '-'}</Descriptions.Item>
          <Descriptions.Item label="Дедлайн">
            {task.deadline ? new Date(task.deadline).toLocaleString('ru-RU') : '-'}
          </Descriptions.Item>
          <Descriptions.Item label="Назначенные волонтеры">
            {assignedVolunteersText}
          </Descriptions.Item>
        </Descriptions>
      </Card>

      {canAcceptOrAssign ? (
        <Card title="Организационные действия">
          {organizationsError ? <Alert type="warning" showIcon message={organizationsError} style={{ marginBottom: 12 }} /> : null}
          <Form
            layout={isMobile ? 'vertical' : 'inline'}
            onFinish={acceptForm.handleSubmit(withConfirm('Принять задачу?', 'После подтверждения задача будет назначена организации.', submitAccept))}
            style={{ marginBottom: 16 }}
          >
            {acceptForm.formState.errors.root ? (
              <Alert type="error" message={acceptForm.formState.errors.root.message} style={{ marginBottom: 12 }} />
            ) : null}
            <Form.Item
              label="Организация"
              validateStatus={acceptForm.formState.errors.org_id ? 'error' : ''}
              help={acceptForm.formState.errors.org_id?.message}
            >
              <Controller
                name="org_id"
                control={acceptForm.control}
                render={({ field }) => (
                  <Select
                    style={{ minWidth: isMobile ? 0 : 220, width: isMobile ? '100%' : undefined }}
                    value={field.value}
                    options={organizationOptions}
                    onChange={field.onChange}
                    placeholder="Выберите организацию"
                  />
                )}
              />
            </Form.Item>
            <Button type="primary" htmlType="submit" loading={acceptForm.formState.isSubmitting}>
              Принять задачу
            </Button>
          </Form>

          <Form layout="vertical" onFinish={assignForm.handleSubmit(submitAssign)}>
            {volunteersError ? <Alert type="warning" showIcon message={volunteersError} style={{ marginBottom: 12 }} /> : null}
            {assignForm.formState.errors.root ? (
              <Alert type="error" message={assignForm.formState.errors.root.message} style={{ marginBottom: 12 }} />
            ) : null}
            <Form.Item
              label="Назначить волонтеров"
              validateStatus={assignForm.formState.errors.user_ids ? 'error' : ''}
              help={assignForm.formState.errors.user_ids?.message}
            >
              <Controller
                name="user_ids"
                control={assignForm.control}
                render={({ field }) => (
                  <Select
                    mode="tags"
                    value={field.value?.map(String)}
                    options={volunteerOptions}
                    placeholder="Выберите или введите ID волонтеров"
                    onChange={(values) => field.onChange(values.map((item) => Number(item)).filter(Boolean))}
                  />
                )}
              />
            </Form.Item>
            <Button htmlType="submit" loading={assignForm.formState.isSubmitting}>
              Назначить
            </Button>
          </Form>
        </Card>
      ) : null}

      {canUpdateStatus ? (
        <Card title="Обновить статус">
          <Form
            layout={isMobile ? 'vertical' : 'inline'}
            onFinish={statusForm.handleSubmit(withConfirm('Обновить статус задачи?', 'Статус изменится сразу после подтверждения.', submitStatus))}
          >
            {statusForm.formState.errors.root ? (
              <Alert type="error" message={statusForm.formState.errors.root.message} style={{ marginBottom: 12 }} />
            ) : null}
            <Form.Item>
              <Controller
                name="status"
                control={statusForm.control}
                render={({ field }) => (
                  <Select
                    value={field.value}
                    style={{ minWidth: isMobile ? 0 : 200, width: isMobile ? '100%' : undefined }}
                    options={taskStatusOptions}
                    onChange={field.onChange}
                  />
                )}
              />
            </Form.Item>
            <Button type="primary" htmlType="submit" loading={statusForm.formState.isSubmitting}>
              Сохранить
            </Button>
          </Form>
        </Card>
      ) : (
        <Typography.Text type="secondary">У вас нет прав на изменение статуса задачи.</Typography.Text>
      )}
    </Space>
  )
}

export default TaskDetailPage
