import { zodResolver } from '@hookform/resolvers/zod'
import { ExclamationCircleOutlined } from '@ant-design/icons'
import { Alert, Button, Card, Checkbox, Col, Form, Input, Row, Spin, Tag, Typography, message } from 'antd'
import { useEffect, useState } from 'react'
import { Controller, useForm } from 'react-hook-form'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { z } from 'zod'
import { createComplaint } from '../api/complaints'
import { getObjectById } from '../api/objects'
import { getApiErrorMessage } from '../utils/errors'

const schema = z.object({
  text: z.string().min(5, 'Опишите проблему минимум в 5 символов'),
  is_anonymous: z.boolean(),
})

const ComplaintFormPage = () => {
  const [searchParams] = useSearchParams()
  const objectId = Number(searchParams.get('object_id'))
  const navigate = useNavigate()

  const [objectInfo, setObjectInfo] = useState(null)
  const [objectLoading, setObjectLoading] = useState(false)
  const [objectError, setObjectError] = useState('')

  useEffect(() => {
    if (!objectId || Number.isNaN(objectId)) return
    setObjectLoading(true)
    getObjectById(objectId)
      .then((data) => {
        setObjectInfo(data)
        setObjectError('')
      })
      .catch(() => {
        setObjectInfo(null)
        setObjectError('Не удалось получить данные объекта. Вы можете отправить жалобу по ID.')
      })
      .finally(() => setObjectLoading(false))
  }, [objectId])

  const {
    handleSubmit,
    control,
    setError,
    formState: { errors, isSubmitting },
  } = useForm({
    resolver: zodResolver(schema),
    defaultValues: {
      text: '',
      is_anonymous: false,
    },
  })

  const onSubmit = async (values) => {
    if (!objectId || Number.isNaN(objectId)) {
      setError('root', { message: 'Не выбран объект для жалобы.' })
      return
    }

    try {
      await createComplaint({
        object_id: objectId,
        text: values.text,
        is_anonymous: values.is_anonymous,
      })
      message.success('Жалоба отправлена.')
      navigate('/map')
    } catch (error) {
      setError('root', { message: getApiErrorMessage(error, 'Не удалось отправить жалобу.') })
    }
  }

  return (
    <Row gutter={18}>
      <Col xs={24} lg={12}>
        <Card
          title={
            <span>
              <ExclamationCircleOutlined style={{ color: '#2d7a4f', marginRight: 8 }} />
              Оставить жалобу
            </span>
          }
        >
          {!objectId || Number.isNaN(objectId) ? (
            <Alert
              type="info"
              showIcon
              message="Сначала выберите объект на карте, затем вернитесь к форме."
              style={{ marginBottom: 16 }}
            />
          ) : (
            <div style={{ marginBottom: 16 }}>
              <Typography.Text type="secondary">Выбранный объект: </Typography.Text>
              {objectLoading ? (
                <Spin size="small" />
              ) : objectInfo ? (
                <Tag color="green">{objectInfo.name}</Tag>
              ) : (
                <Tag color="green">{objectId}</Tag>
              )}
            </div>
          )}
          {objectError ? <Alert type="warning" showIcon message={objectError} style={{ marginBottom: 16 }} /> : null}

          <Form layout="vertical" onFinish={handleSubmit(onSubmit)}>
            {errors.root ? <Alert type="error" message={errors.root.message} style={{ marginBottom: 16 }} /> : null}
            <Form.Item
              label="Описание проблемы"
              validateStatus={errors.text ? 'error' : ''}
              help={errors.text?.message}
            >
              <Controller
                name="text"
                control={control}
                render={({ field }) => (
                  <Input.TextArea rows={6} placeholder="Опишите проблему подробно..." {...field} />
                )}
              />
            </Form.Item>
            <Form.Item>
              <Controller
                name="is_anonymous"
                control={control}
                render={({ field }) => (
                  <Checkbox checked={field.value} onChange={(event) => field.onChange(event.target.checked)}>
                    Отправить анонимно
                  </Checkbox>
                )}
              />
            </Form.Item>
            <Button block type="primary" size="large" htmlType="submit" loading={isSubmitting}>
              Отправить
            </Button>
          </Form>
        </Card>
      </Col>
      <Col xs={24} lg={12}>
        <div
          style={{
            alignItems: 'center',
            background: 'linear-gradient(135deg, #2d7a4f 0%, #52c41a 100%)',
            borderRadius: 12,
            color: '#fff',
            display: 'flex',
            flexDirection: 'column',
            height: '100%',
            justifyContent: 'center',
            minHeight: 420,
            padding: 24,
            textAlign: 'center',
          }}
        >
          <div style={{ fontSize: 56, marginBottom: 12 }}>📍🤝</div>
          <Typography.Title level={3} style={{ color: '#fff', marginBottom: 0 }}>
            Ваша жалоба поможет сделать город чище
          </Typography.Title>
        </div>
      </Col>
    </Row>
  )
}

export default ComplaintFormPage
