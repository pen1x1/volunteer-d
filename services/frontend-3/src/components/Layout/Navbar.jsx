import {
  BarChartOutlined,
  MenuOutlined,
  EnvironmentOutlined,
  ExclamationCircleOutlined,
  LogoutOutlined,
  ProfileOutlined,
  SafetyCertificateOutlined,
  UserOutlined,
} from '@ant-design/icons'
import { Avatar, Button, Drawer, Grid, Menu, Space, Typography, theme } from 'antd'
import { useState } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import { logoutRequest } from '../../api/auth'
import { ROLES } from '../../constants/roles'
import { useAuthStore } from '../../store/authStore'

const menuByRole = {
  [ROLES.GUEST]: [
    { key: '/map', icon: <EnvironmentOutlined />, label: <Link to="/map">Карта</Link> },
  ],
  [ROLES.USER]: [
    { key: '/map', icon: <EnvironmentOutlined />, label: <Link to="/map">Карта</Link> },
    { key: '/complaint', icon: <ExclamationCircleOutlined />, label: <Link to="/complaint">Подать жалобу</Link> },
    { key: '/profile', icon: <UserOutlined />, label: <Link to="/profile">Профиль</Link> },
  ],
  [ROLES.VOLUNTEER]: [
    { key: '/map', icon: <EnvironmentOutlined />, label: <Link to="/map">Карта</Link> },
    { key: '/tasks', icon: <ProfileOutlined />, label: <Link to="/tasks">Мои задачи</Link> },
    { key: '/profile', icon: <UserOutlined />, label: <Link to="/profile">Профиль</Link> },
  ],
  [ROLES.MODERATOR]: [
    { key: '/map', icon: <EnvironmentOutlined />, label: <Link to="/map">Карта</Link> },
    { key: '/moderation', icon: <SafetyCertificateOutlined />, label: <Link to="/moderation">Модерация</Link> },
    { key: '/tasks', icon: <ProfileOutlined />, label: <Link to="/tasks">Задачи</Link> },
    { key: '/profile', icon: <UserOutlined />, label: <Link to="/profile">Профиль</Link> },
  ],
  [ROLES.ADMIN]: [
    { key: '/map', icon: <EnvironmentOutlined />, label: <Link to="/map">Карта</Link> },
    { key: '/moderation', icon: <SafetyCertificateOutlined />, label: <Link to="/moderation">Модерация</Link> },
    { key: '/tasks', icon: <ProfileOutlined />, label: <Link to="/tasks">Задачи</Link> },
    { key: '/admin/stats', icon: <BarChartOutlined />, label: <Link to="/admin/stats">Админ-панель</Link> },
    { key: '/profile', icon: <UserOutlined />, label: <Link to="/profile">Профиль</Link> },
  ],
}

const Navbar = () => {
  const screens = Grid.useBreakpoint()
  const location = useLocation()
  const navigate = useNavigate()
  const { user, isAuthenticated, refreshToken, clearSession } = useAuthStore()
  const [drawerOpen, setDrawerOpen] = useState(false)
  const isMobile = !screens.md
  const { token } = theme.useToken()

  const role = isAuthenticated ? (user?.role ?? ROLES.USER) : ROLES.GUEST
  const items = menuByRole[role] ?? menuByRole[ROLES.GUEST]
  const selectedKey = items.find((item) => location.pathname.startsWith(item.key))?.key ?? ''
  const displayName = user?.full_name?.trim() || user?.email || ''

  const handleLogout = async () => {
    try {
      await logoutRequest(refreshToken)
    } catch {
      /* ignore */
    } finally {
      clearSession()
      navigate('/login')
    }
  }

  const authActions = isAuthenticated ? (
    <Space size={10} wrap>
      <Typography.Text ellipsis style={{ maxWidth: 220 }}>
        {displayName}
      </Typography.Text>
      <Avatar style={{ backgroundColor: token.colorPrimary, verticalAlign: 'middle' }}>
        {(displayName || '?').charAt(0).toUpperCase()}
      </Avatar>
      <Button type="text" icon={<LogoutOutlined />} onClick={handleLogout}>
        Выйти
      </Button>
    </Space>
  ) : (
    <Space size={8} wrap>
      <Button type="link" onClick={() => navigate('/login')}>
        Вход
      </Button>
      <Button type="primary" onClick={() => navigate('/register')}>
        Регистрация
      </Button>
    </Space>
  )

  return (
    <div className="navbar">
      <div className="navbar-logo">
        <div className="navbar-logo-icon">🌿</div>
        <Typography.Title level={4} style={{ color: token.colorPrimary, margin: 0, fontWeight: 700 }}>
          Волонтёрская платформа
        </Typography.Title>
      </div>

      {!isMobile ? (
        <>
          <Menu mode="horizontal" selectedKeys={[selectedKey]} items={items} className="navbar-menu" />
          <div className="navbar-right">{authActions}</div>
        </>
      ) : (
        <Button type="text" icon={<MenuOutlined />} aria-label="Открыть меню" onClick={() => setDrawerOpen(true)} />
      )}

      <Drawer
        title="Меню"
        placement="right"
        open={drawerOpen}
        onClose={() => setDrawerOpen(false)}
        width={320}
      >
        <Menu
          mode="inline"
          selectedKeys={[selectedKey]}
          items={items}
          style={{ borderInlineEnd: 'none', marginBottom: 12 }}
          onClick={() => setDrawerOpen(false)}
        />
        <div className="navbar-drawer-actions">{authActions}</div>
      </Drawer>
    </div>
  )
}

export default Navbar
