import { ReloadOutlined } from '@ant-design/icons'
import { Alert, Button, Card, Col, Progress, Result, Row, Space, Spin, Statistic, Typography, message } from 'antd'
import { useEffect, useState } from 'react'
import { getAdminStats } from '../../api/admin'
import { exportAdminStatsPdf, exportAdminStatsXlsx } from '../../api/exports'
import { downloadBlobResponse } from '../../utils/download'
import { getApiErrorMessage } from '../../utils/errors'

const StatsPage = () => {
  const [stats, setStats] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [exporting, setExporting] = useState('')

  const loadStats = async () => {
    try {
      setLoading(true)
      setError('')
      const data = await getAdminStats()
      setStats(data)
    } catch (err) {
      setError(getApiErrorMessage(err, 'Не удалось загрузить статистику'))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    void loadStats()
  }, [])

  const handleExport = async (format) => {
    try {
      setExporting(format)
      const response = format === 'pdf' ? await exportAdminStatsPdf() : await exportAdminStatsXlsx()
      downloadBlobResponse(response, `admin-stats.${format === 'pdf' ? 'pdf' : 'xlsx'}`)
      message.success(`Экспорт ${format.toUpperCase()} готов`)
    } catch (err) {
      message.error(getApiErrorMessage(err, 'Не удалось выгрузить статистику'))
    } finally {
      setExporting('')
    }
  }

  if (loading) {
    return <Spin />
  }

  if (error && !stats) {
    return (
      <Result
        status="error"
        title="Не удалось загрузить статистику"
        subTitle={error}
        extra={
          <Button type="primary" onClick={loadStats}>
            Повторить
          </Button>
        }
      />
    )
  }

  const cards = [
    { key: 'users', title: 'Пользователи', value: stats?.users || 0, icon: '👥', accent: '#2d7a4f' },
    { key: 'volunteers', title: 'Волонтеры', value: stats?.volunteers || 0, icon: '🧑‍🤝‍🧑', accent: '#3a8d5a' },
    { key: 'moderators', title: 'Модераторы', value: stats?.moderators || 0, icon: '🛡️', accent: '#5a9f77' },
    { key: 'admins', title: 'Администраторы', value: stats?.admins || 0, icon: '👑', accent: '#6cb08b' },
    { key: 'organizations', title: 'Организации', value: stats?.organizations || 0, icon: '🏢', accent: '#4ea66f' },
    { key: 'subActive', title: 'Подписка активна', value: stats?.organizations_subscription_active || 0, icon: '💳', accent: '#5cba64' },
    { key: 'subInactive', title: 'Подписка неактивна', value: stats?.organizations_subscription_inactive || 0, icon: '⏸️', accent: '#91b861' },
    { key: 'subExpired', title: 'Подписка истекла', value: stats?.organizations_subscription_expired || 0, icon: '⏰', accent: '#b6a652' },
    { key: 'complaints', title: 'Жалобы (всего)', value: stats?.complaints || 0, icon: '📋', accent: '#7dbb47' },
    { key: 'complaintsNew', title: 'Жалобы: новые', value: stats?.complaints_new || 0, icon: '🆕', accent: '#8abf52' },
    { key: 'complaintsReview', title: 'Жалобы: на рассмотрении', value: stats?.complaints_in_review || 0, icon: '🔎', accent: '#95c45b' },
    { key: 'complaintsApproved', title: 'Жалобы: одобрены', value: stats?.complaints_approved || 0, icon: '👍', accent: '#74b546' },
    { key: 'complaintsRejected', title: 'Жалобы: отклонены', value: stats?.complaints_rejected || 0, icon: '👎', accent: '#aa9c44' },
    { key: 'complaintsToTask', title: 'Жалобы: в задачи', value: stats?.complaints_converted_to_task || 0, icon: '🔁', accent: '#8db15f' },
    { key: 'tasks', title: 'Задачи (всего)', value: stats?.tasks || 0, icon: '✅', accent: '#63c248' },
    { key: 'tasksNew', title: 'Задачи: новые', value: stats?.tasks_new || 0, icon: '🆕', accent: '#72c752' },
    { key: 'tasksAccepted', title: 'Задачи: приняты', value: stats?.tasks_accepted || 0, icon: '🤝', accent: '#7ec95e' },
    { key: 'tasksInProgress', title: 'Задачи: в работе', value: stats?.tasks_in_progress || 0, icon: '⚙️', accent: '#89cb69' },
    { key: 'tasksDone', title: 'Задачи: выполнены', value: stats?.tasks_done || 0, icon: '🏁', accent: '#63c248' },
    { key: 'tasksCancelled', title: 'Задачи: отменены', value: stats?.tasks_cancelled || 0, icon: '🛑', accent: '#b79b4c' },
  ]

  const complaintsFunnel = [
    { label: 'Новые', value: stats?.complaints_new || 0, color: '#8abf52' },
    { label: 'На рассмотрении', value: stats?.complaints_in_review || 0, color: '#95c45b' },
    { label: 'Одобрены', value: stats?.complaints_approved || 0, color: '#74b546' },
    { label: 'Отклонены', value: stats?.complaints_rejected || 0, color: '#aa9c44' },
    { label: 'Преобразованы в задачу', value: stats?.complaints_converted_to_task || 0, color: '#8db15f' },
  ]

  const complaintsTotal = stats?.complaints || 0

  return (
    <>
      <div style={{ alignItems: 'center', display: 'flex', justifyContent: 'space-between', marginBottom: 16 }}>
        <div>
          <Typography.Title level={3} style={{ margin: 0 }}>
            Статистика платформы
          </Typography.Title>
          <Typography.Text type="secondary">Актуальные показатели по активности волонтёров и заявок</Typography.Text>
        </div>
        <Space>
          <Button onClick={() => handleExport('pdf')} loading={exporting === 'pdf'}>
            PDF
          </Button>
          <Button onClick={() => handleExport('xlsx')} loading={exporting === 'xlsx'}>
            Excel
          </Button>
          <Button icon={<ReloadOutlined />} onClick={loadStats}>
            Обновить
          </Button>
        </Space>
      </div>
      {error ? <Alert type="error" message={error} style={{ marginBottom: 12 }} /> : null}
      <Card
        title="Воронка жалоб"
        style={{ borderRadius: 12, marginBottom: 16 }}
        extra={<Typography.Text type="secondary">Всего жалоб: {complaintsTotal}</Typography.Text>}
      >
        <Space direction="vertical" size={10} style={{ width: '100%' }}>
          {complaintsFunnel.map((step) => {
            const percent = complaintsTotal ? Math.round((step.value / complaintsTotal) * 100) : 0
            return (
              <div key={step.label}>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 4 }}>
                  <Typography.Text>{step.label}</Typography.Text>
                  <Typography.Text type="secondary">
                    {step.value} ({percent}%)
                  </Typography.Text>
                </div>
                <Progress
                  percent={percent}
                  showInfo={false}
                  strokeColor={step.color}
                  trailColor="#f0f0f0"
                  strokeLinecap="round"
                />
              </div>
            )
          })}
        </Space>
      </Card>
      <Row gutter={[16, 16]}>
        {cards.map((card) => (
          <Col xs={24} md={12} lg={8} xl={6} key={card.key}>
            <Card
              styles={{ body: { borderBottom: `3px solid ${card.accent}` } }}
              style={{ borderRadius: 12 }}
            >
              <Typography.Title level={3} style={{ margin: 0 }}>
                {card.icon}
              </Typography.Title>
              <Statistic value={card.value} valueStyle={{ color: '#1f2d26', fontWeight: 700 }} />
              <Typography.Text type="secondary">{card.title}</Typography.Text>
            </Card>
          </Col>
        ))}
      </Row>
    </>
  )
}

export default StatsPage
