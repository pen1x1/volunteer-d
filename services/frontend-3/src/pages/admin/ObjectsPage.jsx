import { zodResolver } from '@hookform/resolvers/zod'
import {
  CompassOutlined,
  EnvironmentOutlined,
  IdcardOutlined,
  PlusCircleOutlined,
  RadarChartOutlined,
  ReadOutlined,
} from '@ant-design/icons'
import { Alert, Button, Empty, Form, Grid, Input, InputNumber, Modal, Popconfirm, Space, Table, message } from 'antd'
import { useEffect, useState } from 'react'
import { Controller, useForm } from 'react-hook-form'
import { z } from 'zod'
import { createObject, deleteObject, getObjects, updateObject } from '../../api/objects'
import EntityCards from '../../components/ui/EntityCards'
import { getApiErrorMessage } from '../../utils/errors'

const schema = z.object({
  name: z.string().min(1, 'Название обязательно'),
  address: z.string().nullable(),
  lat: z.number().nullable(),
  lng: z.number().nullable(),
  object_type: z.string().nullable(),
  external_id: z.string().nullable(),
  source: z.string().min(1),
})

const ObjectsPage = () => {
  const screens = Grid.useBreakpoint()
  const isMobile = !screens.md
  const [objects, setObjects] = useState([])
  const [loading, setLoading] = useState(true)
  const [isModalOpen, setModalOpen] = useState(false)
  const [selectedObject, setSelectedObject] = useState(null)

  const form = useForm({
    resolver: zodResolver(schema),
    defaultValues: {
      name: '',
      address: null,
      lat: null,
      lng: null,
      object_type: null,
      external_id: null,
      source: 'manual',
    },
  })

  const loadObjects = async () => {
    try {
      setLoading(true)
      const data = await getObjects()
      setObjects(data)
    } catch (error) {
      message.error(getApiErrorMessage(error, 'Не удалось загрузить объекты'))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    void loadObjects()
  }, [])

  const openCreate = () => {
    setSelectedObject(null)
    form.reset({
      name: '',
      address: null,
      lat: null,
      lng: null,
      object_type: null,
      external_id: null,
      source: 'manual',
    })
    setModalOpen(true)
  }

  const openEdit = (object) => {
    setSelectedObject(object)
    form.reset({
      name: object.name,
      address: object.address ?? null,
      lat: object.lat ?? null,
      lng: object.lng ?? null,
      object_type: object.object_type ?? null,
      external_id: object.external_id ?? null,
      source: object.source || 'manual',
    })
    setModalOpen(true)
  }

  const submit = async (values) => {
    try {
      if (selectedObject) {
        await updateObject(selectedObject.id, values)
        message.success('Объект обновлен')
      } else {
        await createObject(values)
        message.success('Объект создан')
      }
      setModalOpen(false)
      await loadObjects()
    } catch (error) {
      form.setError('root', { message: getApiErrorMessage(error, 'Не удалось сохранить объект') })
    }
  }

  const remove = async (id) => {
    try {
      await deleteObject(id)
      message.success('Объект удален')
      await loadObjects()
    } catch (error) {
      message.error(getApiErrorMessage(error, 'Не удалось удалить объект'))
    }
  }

  const columns = [
    { title: 'Название', dataIndex: 'name', responsive: ['xs', 'sm', 'md', 'lg'] },
    { title: 'Адрес', dataIndex: 'address', responsive: ['sm', 'md', 'lg'], render: (value) => value || '—' },
    { title: 'Тип', dataIndex: 'object_type', responsive: ['md', 'lg'], render: (value) => value || '—' },
    { title: 'Источник', dataIndex: 'source', responsive: ['lg'], render: (value) => value || '—' },
    {
      title: 'Действия',
      render: (_, row) => (
        <Space>
          <Button size="small" onClick={() => openEdit(row)}>
            Редактировать
          </Button>
          <Popconfirm title={`Удалить объект "${row.name}"?`} onConfirm={() => remove(row.id)}>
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
        Создать объект
      </Button>
      {isMobile ? (
        <EntityCards
          dataSource={objects}
          loading={loading}
          empty={<Empty description="Объекты пока не добавлены" />}
          title={(item) => item.name}
          renderFields={(item) => [
            { label: 'Адрес', value: item.address || '—' },
            { label: 'Тип', value: item.object_type || '—' },
          ]}
          renderActions={(row) => [
            <Button key="edit" size="small" onClick={() => openEdit(row)}>
              Редактировать
            </Button>,
            <Popconfirm key="remove" title={`Удалить объект "${row.name}"?`} onConfirm={() => remove(row.id)}>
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
          dataSource={objects}
          loading={loading}
          scroll={{ x: 'max-content' }}
          locale={{ emptyText: <Empty description="Объекты пока не добавлены" /> }}
        />
      )}

      <Modal
        open={isModalOpen}
        title={
          <span>
            <PlusCircleOutlined style={{ color: '#2d7a4f', marginRight: 8 }} />
            {selectedObject ? 'Редактирование объекта' : 'Новый объект'}
          </span>
        }
        footer={null}
        destroyOnHidden
        onCancel={() => setModalOpen(false)}
      >
        <Form layout="vertical" onFinish={form.handleSubmit(submit)}>
          {form.formState.errors.root ? (
            <Alert type="error" message={form.formState.errors.root.message} style={{ marginBottom: 12 }} />
          ) : null}
          <Form.Item label="Название" validateStatus={form.formState.errors.name ? 'error' : ''} help={form.formState.errors.name?.message}>
            <Controller name="name" control={form.control} render={({ field }) => <Input prefix={<ReadOutlined />} {...field} />} />
          </Form.Item>
          <Form.Item label="Адрес">
            <Controller
              name="address"
              control={form.control}
              render={({ field }) => (
                <Input
                  prefix={<EnvironmentOutlined />}
                  value={field.value ?? ''}
                  onChange={(event) => field.onChange(event.target.value || null)}
                />
              )}
            />
          </Form.Item>
          <Form.Item label="Широта">
            <Controller
              name="lat"
              control={form.control}
              render={({ field }) => (
                <InputNumber
                  prefix={<CompassOutlined />}
                  style={{ width: '100%' }}
                  value={field.value}
                  onChange={(value) => field.onChange(value ?? null)}
                />
              )}
            />
          </Form.Item>
          <Form.Item label="Долгота">
            <Controller
              name="lng"
              control={form.control}
              render={({ field }) => (
                <InputNumber
                  prefix={<RadarChartOutlined />}
                  style={{ width: '100%' }}
                  value={field.value}
                  onChange={(value) => field.onChange(value ?? null)}
                />
              )}
            />
          </Form.Item>
          <Form.Item label="Тип объекта">
            <Controller
              name="object_type"
              control={form.control}
              render={({ field }) => (
                <Input value={field.value ?? ''} onChange={(event) => field.onChange(event.target.value || null)} />
              )}
            />
          </Form.Item>
          <Form.Item label="Внешний ID">
            <Controller
              name="external_id"
              control={form.control}
              render={({ field }) => (
                <Input
                  prefix={<IdcardOutlined />}
                  value={field.value ?? ''}
                  onChange={(event) => field.onChange(event.target.value || null)}
                />
              )}
            />
          </Form.Item>
          <Form.Item label="Источник">
            <Controller name="source" control={form.control} render={({ field }) => <Input prefix={<EnvironmentOutlined />} {...field} />} />
          </Form.Item>
          <Button block size="large" type="primary" htmlType="submit" loading={form.formState.isSubmitting}>
            Сохранить
          </Button>
        </Form>
      </Modal>
    </>
  )
}

export default ObjectsPage
