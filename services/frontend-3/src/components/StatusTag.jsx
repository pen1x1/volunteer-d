import { Tag } from 'antd'

const TASK_STATUS_META = {
  new: { color: 'default', label: 'Новая' },
  accepted: { color: 'blue', label: 'Принята' },
  in_progress: { color: 'gold', label: 'В работе' },
  done: { color: 'green', label: 'Завершена' },
  cancelled: { color: 'red', label: 'Отменена' },
}

const COMPLAINT_STATUS_META = {
  new: { color: 'default', label: 'Новая' },
  in_review: { color: 'gold', label: 'На рассмотрении' },
  approved: { color: 'green', label: 'Одобрена' },
  rejected: { color: 'red', label: 'Отклонена' },
  converted_to_task: { color: 'blue', label: 'Передана в задачу' },
}

export const TaskStatusTag = ({ status }) => {
  const meta = TASK_STATUS_META[status] || { color: 'default', label: status }
  return <Tag color={meta.color}>{meta.label}</Tag>
}

export const ComplaintStatusTag = ({ status }) => {
  const meta = COMPLAINT_STATUS_META[status] || { color: 'default', label: status }
  return <Tag color={meta.color}>{meta.label}</Tag>
}

export const taskStatusOptions = Object.entries(TASK_STATUS_META).map(([value, meta]) => ({
  value,
  label: meta.label,
}))

export const complaintStatusOptions = Object.entries(COMPLAINT_STATUS_META).map(([value, meta]) => ({
  value,
  label: meta.label,
}))
