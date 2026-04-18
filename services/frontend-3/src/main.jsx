import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { ConfigProvider } from 'antd'
import ruRU from 'antd/locale/ru_RU'
import { AppRouter } from './router'
import './index.css'

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <ConfigProvider
      locale={ruRU}
      theme={{
        token: {
          colorPrimary: '#2d7a4f',
          colorSuccess: '#52c41a',
          colorLink: '#2d7a4f',
          borderRadius: 10,
          fontFamily: 'Inter, sans-serif',
        },
      }}
    >
      <AppRouter />
    </ConfigProvider>
  </StrictMode>,
)
