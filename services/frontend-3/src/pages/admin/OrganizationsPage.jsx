import { zodResolver } from '@hookform/resolvers/zod'
import { Alert, Button, Empty, Form, Grid, Input, Modal, Popconfirm, Space, Table, Tag, message } from 'antd'
import { useEffect, useState } from 'react'
import { Controller, useForm } from 'react-hook-form'
import { z } from 'zod'
import EntityCards from '../../components/ui/EntityCards'
import {
  createOrganization,
  deleteOrganization,
  getOrganizations,
  updateOrganization,
} from '../../api/organizations'
import { getApiErrorMessage } from '../../utils/errors'

const schema = z.object({
  name: z.string().min(1, 'Название обязательно'),
  description: z.string().nullable(),
  contact: z.string().max(255).nullable(),
})

const statusTagColor = (status) => {
  if (status === 'active') return 'green'
  if (status === 'expired') return 'orange'
  return 'default'
}

const OrganizationsPage = () => {
  const screens = Grid.useBreakpoint()
  const isMobile = !screens.md
  const [organizations, setOrganizations] = useState([])
  const [loading, setLoading] = useState(true)
  const [isModalOpen, setModalOpen] = useState(false)
  const [selectedOrganization, setSelectedOrganization] = useState(null)

  const form = useForm({
    resolver: zodResolver(schema),
    defaultValues: {
      name: '',
      description: null,
      contact: null,
    },
  })

  const loadOrganizations = async () => {
    try {
      setLoading(true)
      const data = await getOrganizations()
      setOrganizations(data)
    } catch (error) {
      message.error(getApiErrorMessage(error, 'Не удалось загрузить организации'))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    void loadOrganizations()
  }, [])

  const openCreate = () => {
    setSelectedOrganization(null)
    form.reset({ name: '', description: null, contact: null })
    setModalOpen(true)
  }

  const openEdit = (organization) => {
    setSelectedOrganization(organization)
    form.reset({
      name: organization.name,
      description: organization.description ?? null,
      contact: organization.contact ?? null,
    })
    setModalOpen(true)
  }

  const submit = async (values) => {
    try {
      if (selectedOrganization) {
        await updateOrganization(selectedOrganization.id, values)
        message.success('Организация обновлена')
      } else {
        await createOrganization(values)
        message.success('Организация создана')
      }
      setModalOpen(false)
      await loadOrganizations()
    } catch (error) {
      form.setError('root', { message: getApiErrorMessage(error, 'Не удалось сохранить организацию') })
    }
  }

  const remove = async (id) => {
    try {
      await deleteOrganization(id)
      message.success('Организация удалена')
      await loadOrganizations()
    } catch (error) {
      message.error(getApiErrorMessage(error, 'Не удалось удалить организацию'))
    }
  }

  const columns = [
    { title: 'Название', dataIndex: 'name', responsive: ['xs', 'sm', 'md', 'lg'] },
    { title: 'Описание', dataIndex: 'description', responsive: ['md', 'lg'], render: (value) => value || '—' },
    { title: 'Контакт', dataIndex: 'contact', responsive: ['sm', 'md', 'lg'], render: (value) => value || '—' },
    {
      title: 'Подписка',
      dataIndex: 'subscription_status',
      responsive: ['sm', 'md', 'lg'],
      render: (status, row) => (
        <Space direction="vertical" size={2}>
          <Tag color={statusTagColor(status)}>{status || 'inactive'}</Tag>
          <span style={{ color: '#666', fontSize: 12 }}>
            до {row.subscription_expires_at ? new Date(row.subscription_expires_at).toLocaleDateString('ru-RU') : '—'}
          </span>
        </Space>
      ),
    },
    {
      title: 'Действия',
      render: (_, row) => (
        <Space>
          <Button size="small" onClick={() => openEdit(row)}>
            Редактировать
          </Button>
          <Popconfirm title={`Удалить организацию "${row.name}"?`} onConfirm={() => remove(row.id)}>
            <Button size="small" danger>
              Удалить
            </Button>
          </Popconfirm>
        </Space>
      ),
    },
  ]

  return (
    <>
      <Button type="primary" style={{ marginBottom: 12 }} onClick={openCreate} block={isMobile}>
        Создать организацию
      </Button>
      {isMobile ? (
        <EntityCards
          dataSource={organizations}
          loading={loading}
          empty={<Empty description="Организации пока не добавлены" />}
          title={(item) => item.name}
          renderFields={(item) => [
            { label: 'Описание', value: item.description || '—' },
            { label: 'Контакт', value: item.contact || '—' },
            { label: 'Подписка', value: item.subscription_status || 'inactive' },
          ]}
          renderActions={(row) => [
            <Button key="edit" size="small" onClick={() => openEdit(row)}>
              Редактировать
            </Button>,
            <Popconfirm key="remove" title={`Удалить организацию "${row.name}"?`} onConfirm={() => remove(row.id)}>
              <Button size="small" danger>
                Удалить
              </Button>
            </Popconfirm>,
          ]}
        />
      ) : (
        <Table
          rowKey="id"
          columns={columns}
          dataSource={organizations}
          loading={loading}
          scroll={{ x: 'max-content' }}
          locale={{ emptyText: <Empty description="Организации пока не добавлены" /> }}
        />
      )}

      <Modal
        open={isModalOpen}
        title={selectedOrganization ? 'Редактирование организации' : 'Новая организация'}
        footer={null}
        destroyOnHidden
        onCancel={() => setModalOpen(false)}
      >
        <Form layout="vertical" onFinish={form.handleSubmit(submit)}>
          {form.formState.errors.root ? (
            <Alert type="error" message={form.formState.errors.root.message} style={{ marginBottom: 12 }} />
          ) : null}
          <Form.Item label="Название" validateStatus={form.formState.errors.name ? 'error' : ''} help={form.formState.errors.name?.message}>
            <Controller name="name" control={form.control} render={({ field }) => <Input {...field} />} />
          </Form.Item>
          <Form.Item label="Описание">
            <Controller
              name="description"
              control={form.control}
              render={({ field }) => (
                <Input.TextArea
                  rows={4}
                  value={field.value ?? ''}
                  onChange={(event) => field.onChange(event.target.value || null)}
                />
              )}
            />
          </Form.Item>
          <Form.Item label="Контакт">
            <Controller
              name="contact"
              control={form.control}
              render={({ field }) => (
                <Input value={field.value ?? ''} onChange={(event) => field.onChange(event.target.value || null)} />
              )}
            />
          </Form.Item>
          <Button type="primary" htmlType="submit" loading={form.formState.isSubmitting}>
            Сохранить
          </Button>
        </Form>
      </Modal>
    </>
  )
}

export default OrganizationsPage
