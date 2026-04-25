import { Alert, Button, Card, Empty, Grid, Select, Space, Table, message } from 'antd'
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { exportTasksPdf, exportTasksXlsx } from '../api/exports'
import { getTasks } from '../api/tasks'
import ExportButtons from '../components/ExportButtons'
import { TaskStatusTag, taskStatusOptions } from '../components/StatusTag'
import { EXPORT_SUBSCRIPTION_HINT, useExportAccess } from '../hooks/useExportAccess'
import { ROLES } from '../constants/roles'
import { useAuthStore } from '../store/authStore'
import { downloadBlobResponse } from '../utils/download'
import { getApiErrorMessage } from '../utils/errors'

const PAGE_SIZE = 10

const formatDate = (date) => (date ? new Date(date).toLocaleString('ru-RU') : '—')

const TasksPage = () => {
  const { user } = useAuthStore()
  const isVolunteer = user?.role === ROLES.VOLUNTEER
  const { canExport, loading: exportAccessLoading } = useExportAccess()
  const screens = Grid.useBreakpoint()
  const isMobile = !screens.md
  const [statusFilter, setStatusFilter] = useState()
  const [tasks, setTasks] = useState([])
  const [pagination, setPagination] = useState({ current: 1, pageSize: PAGE_SIZE, total: 0 })
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [exporting, setExporting] = useState('')

  const loadTasks = async (page = pagination.current) => {
    try {
      setLoading(true)
      setError('')
      const params = { limit: PAGE_SIZE, offset: (page - 1) * PAGE_SIZE }
      if (statusFilter) params.status = statusFilter
      const data = await getTasks(params)
      setTasks(data.items)
      setPagination({ current: page, pageSize: PAGE_SIZE, total: data.total })
    } catch (err) {
      setError(getApiErrorMessage(err, 'Не удалось загрузить задачи.'))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadTasks(1)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [statusFilter])

  const handleExport = async (format) => {
    try {
      setExporting(format)
      const params = statusFilter ? { status: statusFilter } : {}
      const response = format === 'pdf' ? await exportTasksPdf(params) : await exportTasksXlsx(params)
      downloadBlobResponse(response, `tasks.${format === 'pdf' ? 'pdf' : 'xlsx'}`)
      message.success(`Выгрузка ${format.toUpperCase()} готова`)
    } catch (err) {
      message.error(getApiErrorMessage(err, 'Не удалось выгрузить задачи'))
    } finally {
      setExporting('')
    }
  }

  const columns = [
    { title: 'ID', dataIndex: 'id', width: 70 },
    { title: 'Название', dataIndex: 'title', ellipsis: true, responsive: ['xs', 'sm', 'md', 'lg'] },
    {
      title: 'Статус',
      dataIndex: 'status',
      width: 160,
      responsive: ['sm', 'md', 'lg'],
      render: (status) => <TaskStatusTag status={status} />,
    },
    {
      title: 'Дедлайн',
      dataIndex: 'deadline',
      width: 200,
      responsive: ['md', 'lg'],
      render: formatDate,
    },
    {
      title: 'Детали',
      width: 120,
      render: (_, row) => <Link to={`/tasks/${row.id}`}>Открыть</Link>,
    },
  ]

  return (
    <Card
      title={isVolunteer ? 'Мои задачи' : 'Задачи'}
      extra={
        <Space wrap>
          <Select
            allowClear
            style={{ width: isMobile ? '100%' : 220 }}
            placeholder="Фильтр по статусу"
            value={statusFilter}
            options={taskStatusOptions}
            onChange={(value) => setStatusFilter(value)}
          />
          {!isVolunteer ? (
            <ExportButtons
              exporting={exporting}
              onExportPdf={() => handleExport('pdf')}
              onExportXlsx={() => handleExport('xlsx')}
            />
          ) : null}
        </Space>
      }
    >
      {error ? <Alert type="error" message={error} style={{ marginBottom: 16 }} /> : null}
      {!isVolunteer && !exportAccessLoading && !canExport ? (
        <Alert type="info" showIcon message={EXPORT_SUBSCRIPTION_HINT} style={{ marginBottom: 16 }} />
      ) : null}
      <Table
        rowKey="id"
        loading={loading}
        columns={columns}
        dataSource={tasks}
        locale={{
          emptyText: (
            <Empty
              description={
                isVolunteer ? 'На вас пока не назначено ни одной задачи' : 'Задач по выбранному фильтру нет'
              }
            />
          ),
        }}
        scroll={{ x: 'max-content' }}
        pagination={{
          current: pagination.current,
          pageSize: pagination.pageSize,
          total: pagination.total,
          showSizeChanger: false,
          onChange: (page) => loadTasks(page),
        }}
      />
    </Card>
  )
}

export default TasksPage
