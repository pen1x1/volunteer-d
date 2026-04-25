import { CheckCircleOutlined, CloseCircleOutlined } from '@ant-design/icons'
import {
  Alert,
  Button,
  Card,
  Empty,
  Form,
  Grid,
  Modal,
  Select,
  Space,
  Table,
  Typography,
  message,
} from 'antd'
import { useEffect, useMemo, useState } from 'react'
import { Controller, useForm } from 'react-hook-form'
import { getComplaints, moderateComplaint } from '../api/complaints'
import { exportComplaintsPdf, exportComplaintsXlsx } from '../api/exports'
import { getOrganizations } from '../api/organizations'
import ExportButtons from '../components/ExportButtons'
import EntityCards from '../components/ui/EntityCards'
import { EXPORT_SUBSCRIPTION_HINT, useExportAccess } from '../hooks/useExportAccess'
import { ComplaintStatusTag, complaintStatusOptions } from '../components/StatusTag'
import { downloadBlobResponse } from '../utils/download'
import { getApiErrorMessage } from '../utils/errors'

const PAGE_SIZE = 10

const ModerationPage = () => {
  const { canExport, loading: exportAccessLoading } = useExportAccess()
  const [statusFilter, setStatusFilter] = useState('new')
  const [pagination, setPagination] = useState({ current: 1, pageSize: PAGE_SIZE, total: 0 })
  const [complaints, setComplaints] = useState([])
  const [organizations, setOrganizations] = useState([])
  const [loading, setLoading] = useState(true)
  const [exporting, setExporting] = useState('')
  const [error, setError] = useState('')
  const [organizationsError, setOrganizationsError] = useState('')
  const screens = Grid.useBreakpoint()
  const isMobile = !screens.md

  const [decisionModal, setDecisionModal] = useState({ open: false, complaint: null, decision: 'approved' })
  const decisionForm = useForm({ defaultValues: { org_id: undefined } })

  const orgOptions = useMemo(
    () => organizations.map((org) => ({ value: org.id, label: org.name })),
    [organizations],
  )

  const loadComplaints = async (page = pagination.current) => {
    try {
      setLoading(true)
      setError('')
      const offset = (page - 1) * PAGE_SIZE
      const params = { limit: PAGE_SIZE, offset }
      if (statusFilter) params.status = statusFilter
      const data = await getComplaints(params)
      setComplaints(data.items)
      setPagination({ current: page, pageSize: PAGE_SIZE, total: data.total })
    } catch (err) {
      setError(getApiErrorMessage(err, 'Не удалось загрузить жалобы.'))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadComplaints(1)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [statusFilter])

  useEffect(() => {
    getOrganizations()
      .then((data) => {
        setOrganizations(data)
        setOrganizationsError('')
      })
      .catch(() => {
        setOrganizations([])
        setOrganizationsError('Список организаций временно недоступен. Одобрение возможно без выбора организации.')
      })
  }, [])

  const openDecision = (complaint, decision) => {
    decisionForm.reset({ org_id: undefined })
    setDecisionModal({ open: true, complaint, decision })
  }

  const executeDecision = async (values) => {
    const { complaint, decision } = decisionModal
    if (!complaint) return
    try {
      await moderateComplaint(complaint.id, {
        decision,
        org_id: decision === 'approved' ? values.org_id ?? null : null,
      })
      message.success(decision === 'approved' ? 'Жалоба одобрена. Создана задача.' : 'Жалоба отклонена.')
      setDecisionModal({ open: false, complaint: null, decision: 'approved' })
      await loadComplaints(pagination.current)
    } catch (err) {
      decisionForm.setError('root', { message: getApiErrorMessage(err, 'Не удалось обработать жалобу.') })
    }
  }

  const submitDecision = (values) => {
    const { decision } = decisionModal
    const actionText = decision === 'approved' ? 'одобрить жалобу и создать задачу' : 'отклонить жалобу'
    Modal.confirm({
      title: 'Подтвердите действие',
      content: `Вы уверены, что хотите ${actionText}?`,
      okText: 'Подтвердить',
      cancelText: 'Отмена',
      okButtonProps: { danger: decision === 'rejected' },
      onOk: async () => {
        await executeDecision(values)
      },
    })
  }

  const columns = [
    { title: 'ID', dataIndex: 'id', width: 70 },
    { title: 'Объект', dataIndex: 'object_id', width: 100, responsive: ['sm', 'md', 'lg'] },
    { title: 'Текст', dataIndex: 'text', ellipsis: true, responsive: ['xs', 'sm', 'md', 'lg'] },
    {
      title: 'Аноним',
      dataIndex: 'is_anonymous',
      width: 100,
      responsive: ['md', 'lg'],
      render: (v) => (v ? 'Да' : 'Нет'),
    },
    {
      title: 'Создана',
      dataIndex: 'created_at',
      width: 180,
      responsive: ['md', 'lg'],
      render: (v) => new Date(v).toLocaleString('ru-RU'),
    },
    {
      title: 'Статус',
      dataIndex: 'status',
      width: 180,
      render: (status) => <ComplaintStatusTag status={status} />,
    },
    {
      title: 'Действия',
      width: 280,
      render: (_, complaint) => {
        const canModerate = ['new', 'in_review'].includes(complaint.status)
        return (
          <Space>
            <Button
              type="primary"
              size="small"
              icon={<CheckCircleOutlined />}
              disabled={!canModerate}
              onClick={() => openDecision(complaint, 'approved')}
            >
              Одобрить
            </Button>
            <Button
              danger
              size="small"
              icon={<CloseCircleOutlined />}
              disabled={!canModerate}
              onClick={() => openDecision(complaint, 'rejected')}
            >
              Отклонить
            </Button>
          </Space>
        )
      },
    },
  ]

  const handleExport = async (format) => {
    try {
      setExporting(format)
      const params = statusFilter ? { status: statusFilter } : {}
      const response =
        format === 'pdf' ? await exportComplaintsPdf(params) : await exportComplaintsXlsx(params)
      downloadBlobResponse(response, `complaints.${format === 'pdf' ? 'pdf' : 'xlsx'}`)
      message.success(`Выгрузка ${format.toUpperCase()} готова`)
    } catch (err) {
      message.error(getApiErrorMessage(err, 'Не удалось выгрузить жалобы'))
    } finally {
      setExporting('')
    }
  }

  return (
    <Card
      title="Модерация жалоб"
      extra={
        <Space wrap>
          <Select
            allowClear
            style={{ minWidth: isMobile ? 0 : 220, width: isMobile ? '100%' : undefined }}
            placeholder="Все статусы"
            value={statusFilter}
            options={complaintStatusOptions}
            onChange={(value) => setStatusFilter(value)}
          />
          <ExportButtons
            exporting={exporting}
            onExportPdf={() => handleExport('pdf')}
            onExportXlsx={() => handleExport('xlsx')}
          />
        </Space>
      }
    >
      {error ? <Alert type="error" message={error} style={{ marginBottom: 16 }} /> : null}
      {!exportAccessLoading && !canExport ? (
        <Alert type="info" showIcon message={EXPORT_SUBSCRIPTION_HINT} style={{ marginBottom: 16 }} />
      ) : null}
      {organizationsError ? <Alert type="warning" showIcon message={organizationsError} style={{ marginBottom: 16 }} /> : null}
      {isMobile ? (
        <EntityCards
          dataSource={complaints}
          loading={loading}
          empty={<Empty description="Жалоб по выбранному фильтру нет" />}
          title={(item) => `Жалоба #${item.id}`}
          renderFields={(item) => [
            { label: 'Статус', value: <ComplaintStatusTag status={item.status} /> },
            { label: 'Объект', value: item.object_id ?? '—' },
            { label: 'Текст', value: item.text || '—' },
          ]}
          renderActions={(complaint) => {
            const canModerate = ['new', 'in_review'].includes(complaint.status)
            return [
              <Button
                key="approve"
                type="primary"
                size="small"
                icon={<CheckCircleOutlined />}
                disabled={!canModerate}
                onClick={() => openDecision(complaint, 'approved')}
              >
                Одобрить
              </Button>,
              <Button
                key="reject"
                danger
                size="small"
                icon={<CloseCircleOutlined />}
                disabled={!canModerate}
                onClick={() => openDecision(complaint, 'rejected')}
              >
                Отклонить
              </Button>,
            ]
          }}
        />
      ) : (
        <Table
          rowKey="id"
          loading={loading}
          columns={columns}
          dataSource={complaints}
          scroll={{ x: 'max-content' }}
          locale={{ emptyText: <Empty description="Жалоб по выбранному фильтру нет" /> }}
          pagination={{
            current: pagination.current,
            pageSize: pagination.pageSize,
            total: pagination.total,
            showSizeChanger: false,
            size: 'default',
            onChange: (page) => loadComplaints(page),
          }}
        />
      )}

      <Modal
        open={decisionModal.open}
        title={decisionModal.decision === 'approved' ? 'Одобрить жалобу' : 'Отклонить жалобу'}
        onCancel={() => setDecisionModal({ open: false, complaint: null, decision: 'approved' })}
        footer={null}
        destroyOnHidden
      >
        <Form layout="vertical" onFinish={decisionForm.handleSubmit(submitDecision)}>
          {decisionForm.formState.errors.root ? (
            <Alert
              type="error"
              message={decisionForm.formState.errors.root.message}
              style={{ marginBottom: 12 }}
            />
          ) : null}
          {decisionModal.complaint ? (
            <Typography.Paragraph type="secondary">
              Жалоба #{decisionModal.complaint.id}: {decisionModal.complaint.text}
            </Typography.Paragraph>
          ) : null}
          {decisionModal.decision === 'approved' ? (
            <Form.Item label="Организация для задачи (опционально)">
              <Controller
                name="org_id"
                control={decisionForm.control}
                render={({ field }) => (
                  <Select
                    allowClear
                    value={field.value}
                    options={orgOptions}
                    onChange={(v) => field.onChange(v ?? undefined)}
                    placeholder="Будет выбрана автоматически"
                  />
                )}
              />
            </Form.Item>
          ) : null}
          <Button
            type="primary"
            htmlType="submit"
            danger={decisionModal.decision === 'rejected'}
            loading={decisionForm.formState.isSubmitting}
            block
          >
            {decisionModal.decision === 'approved' ? 'Одобрить и создать задачу' : 'Отклонить'}
          </Button>
        </Form>
      </Modal>
    </Card>
  )
}

export default ModerationPage
