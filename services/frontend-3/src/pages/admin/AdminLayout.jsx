import { BankOutlined, BarChartOutlined, EnvironmentOutlined, MenuOutlined, TeamOutlined } from '@ant-design/icons'
import { Button, Drawer, Grid, Layout, Menu, Typography, theme } from 'antd'
import { useState } from 'react'
import { Link, Outlet, useLocation } from 'react-router-dom'

const { Sider, Content } = Layout

const menuItems = [
  { key: '/admin/stats', icon: <BarChartOutlined />, label: <Link to="/admin/stats">Статистика</Link> },
  { key: '/admin/users', icon: <TeamOutlined />, label: <Link to="/admin/users">Пользователи</Link> },
  { key: '/admin/organizations', icon: <BankOutlined />, label: <Link to="/admin/organizations">Организации</Link> },
  { key: '/admin/objects', icon: <EnvironmentOutlined />, label: <Link to="/admin/objects">Объекты</Link> },
]

const AdminLayout = () => {
  const screens = Grid.useBreakpoint()
  const location = useLocation()
  const [mobileOpen, setMobileOpen] = useState(false)
  const isMobile = !screens.md
  const { token } = theme.useToken()
  const selectedKey = menuItems.find((item) => location.pathname.startsWith(item.key))?.key || '/admin/stats'
  const adminMenu = (
    <Menu
      className="admin-sider-menu"
      mode="inline"
      theme="light"
      style={{ background: token.colorBgContainer }}
      selectedKeys={[selectedKey]}
      items={menuItems}
      onClick={() => setMobileOpen(false)}
    />
  )

  return (
    <Layout style={{ background: '#fff', borderRadius: 8, minHeight: 'calc(100vh - 130px)' }}>
      {!isMobile && (
        <Sider width={260} theme="light" style={{ background: token.colorBgContainer }}>
          <Typography.Title level={5} style={{ color: token.colorPrimary, padding: 16, marginBottom: 0 }}>
            🌿 Волонтёрская платформа
          </Typography.Title>
          {adminMenu}
        </Sider>
      )}
      <Content style={{ padding: screens.md ? 16 : 12 }}>
        {isMobile && (
          <>
            <Button icon={<MenuOutlined />} onClick={() => setMobileOpen(true)} style={{ marginBottom: 12 }}>
              Разделы админки
            </Button>
            <Drawer
              title="Админ-навигация"
              placement="left"
              open={mobileOpen}
              onClose={() => setMobileOpen(false)}
              width={300}
              styles={{ body: { background: token.colorBgContainer, padding: 0 } }}
            >
              {adminMenu}
            </Drawer>
          </>
        )}
        <Outlet />
      </Content>
    </Layout>
  )
}

export default AdminLayout
