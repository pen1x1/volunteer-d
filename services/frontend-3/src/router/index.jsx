import { InfoCircleOutlined } from '@ant-design/icons'
import { Alert, Empty } from 'antd'
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import ProtectedRoute from '../components/ProtectedRoute'
import AppLayout from '../components/Layout/AppLayout'
import { ROLES } from '../constants/roles'
import ComplaintFormPage from '../pages/ComplaintFormPage'
import LoginPage from '../pages/LoginPage'
import ModerationPage from '../pages/ModerationPage'
import MapPage from '../pages/MapPage'
import ProfilePage from '../pages/ProfilePage'
import RegisterPage from '../pages/RegisterPage'
import TaskDetailPage from '../pages/TaskDetailPage'
import TasksPage from '../pages/TasksPage'
import AdminLayout from '../pages/admin/AdminLayout'
import ObjectsPage from '../pages/admin/ObjectsPage'
import OrganizationsPage from '../pages/admin/OrganizationsPage'
import StatsPage from '../pages/admin/StatsPage'
import UsersPage from '../pages/admin/UsersPage'

const NoAccessPage = () => (
  <Alert
    type="info"
    showIcon
    icon={<InfoCircleOutlined style={{ color: '#2d7a4f' }} />}
    message="Недостаточно прав для просмотра страницы."
  />
)
const NotFoundPage = () => <Empty description="Страница не найдена" />

export const AppRouter = () => (
  <BrowserRouter>
    <Routes>
      <Route path="/" element={<Navigate to="/map" replace />} />
      <Route element={<AppLayout />}>
        <Route path="/map" element={<MapPage />} />
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
        <Route path="/complaint" element={<ComplaintFormPage />} />

        <Route
          element={
            <ProtectedRoute allowedRoles={[ROLES.USER, ROLES.VOLUNTEER, ROLES.MODERATOR, ROLES.ADMIN]} />
          }
        >
          <Route path="/profile" element={<ProfilePage />} />
        </Route>

        <Route element={<ProtectedRoute allowedRoles={[ROLES.VOLUNTEER, ROLES.MODERATOR, ROLES.ADMIN]} />}>
          <Route path="/tasks" element={<TasksPage />} />
          <Route path="/tasks/:id" element={<TaskDetailPage />} />
        </Route>

        <Route element={<ProtectedRoute allowedRoles={[ROLES.MODERATOR, ROLES.ADMIN]} />}>
          <Route path="/moderation" element={<ModerationPage />} />
        </Route>

        <Route element={<ProtectedRoute allowedRoles={[ROLES.ADMIN]} />}>
          <Route path="/admin" element={<AdminLayout />}>
            <Route index element={<Navigate to="/admin/stats" replace />} />
            <Route path="stats" element={<StatsPage />} />
            <Route path="users" element={<UsersPage />} />
            <Route path="organizations" element={<OrganizationsPage />} />
            <Route path="objects" element={<ObjectsPage />} />
          </Route>
        </Route>

        <Route path="/forbidden" element={<NoAccessPage />} />
        <Route path="*" element={<NotFoundPage />} />
      </Route>
    </Routes>
  </BrowserRouter>
)
