import { Grid, Layout } from 'antd'
import { Outlet } from 'react-router-dom'
import SupportChat from '../SupportChat'
import Navbar from './Navbar'

const { Header, Content } = Layout

const AppLayout = () => {
  const screens = Grid.useBreakpoint()
  const contentPadding = screens.md ? 24 : 12
  const headerPadding = screens.md ? '16px 24px 0' : '12px 12px 0'

  return (
    <Layout style={{ minHeight: '100vh', background: '#f4f8f5' }}>
      <Header style={{ background: 'transparent', height: 'auto', lineHeight: 'normal', padding: headerPadding }}>
        <Navbar />
      </Header>
      <Content style={{ padding: contentPadding }}>
        <Outlet />
      </Content>
      <SupportChat />
    </Layout>
  )
}

export default AppLayout
