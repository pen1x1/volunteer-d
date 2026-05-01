import { zodResolver } from '@hookform/resolvers/zod'
import { EditOutlined, LockOutlined } from '@ant-design/icons'
import { Alert, Avatar, Button, Empty, Form, Grid, Input, Modal, Select, Space, Table, Tag, Typography, message } from 'antd'
import { useEffect, useMemo, useState } from 'react'
import { Controller, useForm } from 'react-hook-form'
import { z } from 'zod'
import { getAdminUsers, resetUserPassword, updateAdminUser } from '../../api/admin'
import EntityCards from '../../components/ui/EntityCards'
import { getOrganizations } from '../../api/organizations'
import { getApiErrorMessage } from '../../utils/errors'

const editSchema = z.object({
  full_name: z.string().max(255).nullable(),
  role_name: z.enum(['guest', 'user', 'volunteer', 'moderator', 'admin']).nullable(),
  org_id: z.number().int().positive().nullable(),
})

const resetPasswordSchema = z.object({
  new_password: z.string().min(6, 'Минимум 6 символов'),
})

const roleColors = {
  admin: 'red',
  moderator: 'orange',
  volunteer: 'green',
  user: 'blue',
  guest: 'default',
}

const PAGE_SIZE = 20

const UsersPage = () => {
  const screens = Grid.useBreakpoint()
  const isMobile = !screens.md
  const [users, setUsers] = useState([])
  const [organizations, setOrganizations] = useState([])
  const [loading, setLoading] = useState(true)
  const [pagination, setPagination] = useState({ current: 1, pageSize: PAGE_SIZE, total: 0 })
  const [selectedUser, setSelectedUser] = useState(null)
  const [isEditOpen, setEditOpen] = useState(false)
  const [isResetOpen, setResetOpen] = useState(false)

  const editForm = useForm({
    resolver: zodResolver(editSchema),
    defaultValues: { full_name: null, role_name: null, org_id: null },
  })
  const resetForm = useForm({
    resolver: zodResolver(resetPasswordSchema),
    defaultValues: { new_password: '' },
  })

  const loadData = async (page = pagination.current) => {
    try {
      setLoading(true)
      const [usersData, organizationsData] = await Promise.all([
        getAdminUsers({ limit: PAGE_SIZE, offset: (page - 1) * PAGE_SIZE }),
        getOrganizations(),
      ])
      setUsers(usersData.items)
      setPagination({ current: page, pageSize: PAGE_SIZE, total: usersData.total })
      setOrganizations(organizationsData)
    } catch (error) {
      message.error(getApiErrorMessage(error, 'Не удалось загрузить пользователей'))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadData(1)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  const orgOptions = useMemo(
    () => organizations.map((org) => ({ value: org.id, label: org.name })),
    [organizations],
  )

  const openEdit = (user) => {
    setSelectedUser(user)
    editForm.reset({
      full_name: user.full_name ?? null,
      role_name: user.role_name ?? null,
      org_id: user.org_id ?? null,
    })
    setEditOpen(true)
  }

  const openReset = (user) => {
    setSelectedUser(user)
    resetForm.reset({ new_password: '' })
    setResetOpen(true)
  }

  const handleEditSubmit = async (values) => {
    if (!selectedUser) {
      return
    }
    try {
      await updateAdminUser(selectedUser.id, values)
      message.success('Пользователь обновлен')
      setEditOpen(false)
      await loadData()
    } catch (error) {
      editForm.setError('root', { message: getApiErrorMessage(error, 'Не удалось обновить пользователя') })
    }
  }

  const handleResetSubmit = async (values) => {
    if (!selectedUser) {
      return
    }
    try {
      await resetUserPassword(selectedUser.id, values)
      message.success('Пароль сброшен')
      setResetOpen(false)
    } catch (error) {
      resetForm.setError('root', { message: getApiErrorMessage(error, 'Не удалось сбросить пароль') })
    }
  }

  const columns = [
    {
      title: 'Пользователь',
      dataIndex: 'email',
      render: (email) => (
        <Space size={8}>
          <Avatar size="small">
            {email?.charAt(0)?.toUpperCase() || '?'}
          </Avatar>
          {email}
        </Space>
      ),
    },
    {
      title: 'Роль',
      dataIndex: 'role_name',
      responsive: ['sm', 'md', 'lg'],
      render: (role) => <Tag color={roleColors[role] || 'default'}>{role}</Tag>,
    },
    {
      title: 'Организация',
      dataIndex: 'org_id',
      responsive: ['md', 'lg'],
      render: (orgId) => organizations.find((o) => o.id === orgId)?.name ?? '—',
    },
    {
      title: 'Действия',
      render: (_, row) => (
        <Space>
          <Button type="primary" size="small" icon={<EditOutlined />} onClick={() => openEdit(row)}>
            Редактировать
          </Button>
          <Button danger size="small" icon={<LockOutlined />} onClick={() => openReset(row)}>
            Сброс пароля
          </Button>
        </Space>
      ),
    },
  ]

  return (
    <>
      <Typography.Title level={4}>Пользователи ({pagination.total})</Typography.Title>
      {isMobile ? (
        <EntityCards
          dataSource={users}
          loading={loading}
          empty={<Empty description="Пользователи пока не добавлены" />}
          title={(item) => item.email}
          renderFields={(item) => [
            { label: 'Роль', value: item.role_name ?? '—' },
            { label: 'Организация', value: organizations.find((o) => o.id === item.org_id)?.name ?? '—' },
          ]}
          renderActions={(row) => [
            <Button key="edit" type="primary" size="small" icon={<EditOutlined />} onClick={() => openEdit(row)}>
              Редактировать
            </Button>,
            <Button key="reset" danger size="small" icon={<LockOutlined />} onClick={() => openReset(row)}>
              Сброс пароля
            </Button>,
          ]}
        />
      ) : (
        <Table
          rowKey="id"
          columns={columns}
          dataSource={users}
          loading={loading}
          scroll={{ x: 'max-content' }}
          locale={{ emptyText: <Empty description="Пользователи пока не добавлены" /> }}
          pagination={{
            current: pagination.current,
            pageSize: pagination.pageSize,
            total: pagination.total,
            showSizeChanger: false,
            onChange: (page) => loadData(page),
          }}
        />
      )}

      <Modal
        open={isEditOpen}
        title="Редактирование пользователя"
        onCancel={() => setEditOpen(false)}
        footer={null}
        destroyOnHidden
      >
        <Form layout="vertical" onFinish={editForm.handleSubmit(handleEditSubmit)}>
          {editForm.formState.errors.root ? (
            <Alert type="error" message={editForm.formState.errors.root.message} style={{ marginBottom: 12 }} />
          ) : null}
          <Form.Item label="ФИО">
            <Controller name="full_name" control={editForm.control} render={({ field }) => <Input {...field} value={field.value ?? ''} onChange={(e) => field.onChange(e.target.value || null)} />} />
          </Form.Item>
          <Form.Item label="Роль">
            <Controller
              name="role_name"
              control={editForm.control}
              render={({ field }) => (
                <Select
                  allowClear
                  value={field.value}
                  onChange={(value) => field.onChange(value ?? null)}
                  options={['guest', 'user', 'volunteer', 'moderator', 'admin'].map((role) => ({
                    value: role,
                    label: role,
                  }))}
                />
              )}
            />
          </Form.Item>
          <Form.Item label="Организация">
            <Controller
              name="org_id"
              control={editForm.control}
              render={({ field }) => (
                <Select
                  allowClear
                  value={field.value}
                  options={orgOptions}
                  onChange={(value) => field.onChange(value ?? null)}
                />
              )}
            />
          </Form.Item>
          <Button htmlType="submit" type="primary" loading={editForm.formState.isSubmitting}>
            Сохранить
          </Button>
        </Form>
      </Modal>

      <Modal open={isResetOpen} title="Сброс пароля" onCancel={() => setResetOpen(false)} footer={null} destroyOnHidden>
        <Form layout="vertical" onFinish={resetForm.handleSubmit(handleResetSubmit)}>
          {resetForm.formState.errors.root ? (
            <Alert type="error" message={resetForm.formState.errors.root.message} style={{ marginBottom: 12 }} />
          ) : null}
          <Form.Item
            label="Новый пароль"
            validateStatus={resetForm.formState.errors.new_password ? 'error' : ''}
            help={resetForm.formState.errors.new_password?.message}
          >
            <Controller
              name="new_password"
              control={resetForm.control}
              render={({ field }) => <Input.Password {...field} />}
            />
          </Form.Item>
          <Button htmlType="submit" type="primary" loading={resetForm.formState.isSubmitting}>
            Сбросить пароль
          </Button>
        </Form>
      </Modal>
    </>
  )
}

export default UsersPage
