import { CheckCircleOutlined, EnvironmentOutlined, FileTextOutlined } from '@ant-design/icons'
import { Col, Grid, Row, Space, Typography } from 'antd'
import MapContainer from '../components/Map/MapContainer'

const STEPS = [
  { icon: <EnvironmentOutlined />, text: 'Выберите объект на карте или из списка' },
  { icon: <FileTextOutlined />, text: 'Опишите проблему' },
  { icon: <CheckCircleOutlined />, text: 'Волонтёры займутся решением' },
]

const MapPage = () => {
  const screens = Grid.useBreakpoint()
  const isMobile = !screens.md

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
    {/* Шапка */}
    <div
      style={{
        alignItems: 'center',
        background: 'linear-gradient(135deg, #2d7a4f 0%, #52c41a 100%)',
        borderRadius: 12,
        color: '#fff',
        display: 'flex',
        justifyContent: 'space-between',
        padding: '20px 28px',
      }}
    >
      <div>
        <Typography.Title level={3} style={{ color: '#fff', margin: 0 }}>
          Карта обращений
        </Typography.Title>
        <Typography.Text style={{ color: 'rgba(255,255,255,0.88)', fontSize: 14 }}>
          Оставьте жалобу на проблемный объект — волонтёры помогут
        </Typography.Text>
      </div>
      <Row gutter={[24, 0]} style={{ flex: 1, justifyContent: 'flex-end', maxWidth: 600 }}>
        {STEPS.map((step, index) => (
          <Col key={index} xs={0} md={8}>
            <div style={{ display: 'flex', alignItems: 'flex-start', gap: 8 }}>
              <div style={{ background: 'rgba(255,255,255,0.25)', borderRadius: '50%', width: 28, height: 28, display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0, fontSize: 14 }}>
                {step.icon}
              </div>
              <Typography.Text style={{ color: 'rgba(255,255,255,0.92)', fontSize: 13, lineHeight: 1.4 }}>
                {step.text}
              </Typography.Text>
            </div>
          </Col>
        ))}
      </Row>
    </div>
      {isMobile && (
        <Space direction="vertical" size={8}>
          {STEPS.map((step, index) => (
            <Typography.Text key={index} type="secondary">
              {step.icon} {step.text}
            </Typography.Text>
          ))}
        </Space>
      )}

    {/* Карта — занимает основное пространство */}
    <MapContainer />
  </div>
  )
}

export default MapPage
