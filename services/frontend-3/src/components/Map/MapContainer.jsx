import { EnvironmentOutlined, InfoCircleOutlined, SearchOutlined } from '@ant-design/icons'
import { Alert, Badge, Button, Empty, Grid, Input, List, Segmented, Spin, Tag, Typography } from 'antd'
import { load } from '@2gis/mapgl'
import { useEffect, useMemo, useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { getObjects } from '../../api/objects'
import { createObjectMarker } from './ObjectMarker'

const DEFAULT_CENTER = [55.100565, 51.787509]
const DEFAULT_ZOOM = 12

const MapContainer = () => {
  const screens = Grid.useBreakpoint()
  const mapRef = useRef(null)
  const mapglApiRef = useRef(null)
  const containerRef = useRef(null)
  const markersRef = useRef([])
  const navigate = useNavigate()

  const [objects, setObjects] = useState([])
  const [selectedObject, setSelectedObject] = useState(null)
  const [loading, setLoading] = useState(true)
  const [mapReady, setMapReady] = useState(false)
  const [error, setError] = useState('')
  const [search, setSearch] = useState('')
  const [mobileView, setMobileView] = useState('list')
  const isMobile = !screens.lg

  const mapKey = useMemo(() => import.meta.env.VITE_2GIS_API_KEY, [])

  useEffect(() => {
    let isMounted = true
    const fetchObjects = async () => {
      try {
        const data = await getObjects()
        if (isMounted) setObjects(data)
      } catch {
        if (isMounted) setError('Не удалось загрузить объекты карты.')
      } finally {
        if (isMounted) setLoading(false)
      }
    }
    void fetchObjects()
    return () => { isMounted = false }
  }, [])

  useEffect(() => {
    if (!mapKey || !containerRef.current || mapRef.current) return
    let isMounted = true

    const initMap = async () => {
      try {
        const mapglApi = await load()
        if (!isMounted || !containerRef.current) return
        mapglApiRef.current = mapglApi
        const map = new mapglApi.Map(containerRef.current, {
          center: DEFAULT_CENTER,
          key: mapKey,
          zoom: DEFAULT_ZOOM,
        })
        mapRef.current = map
        if (isMounted) setMapReady(true)
      } catch {
        if (isMounted) setError('Не удалось инициализировать карту 2GIS.')
      }
    }

    void initMap()
    return () => {
      isMounted = false
      markersRef.current.forEach((m) => m.destroy())
      markersRef.current = []
      if (mapRef.current) mapRef.current.destroy()
      mapRef.current = null
      mapglApiRef.current = null
    }
  }, [mapKey])

  // Ставим маркеры только когда И объекты загружены, И карта готова
  useEffect(() => {
    if (!mapReady || !mapRef.current || !mapglApiRef.current) return

    markersRef.current.forEach((m) => m.destroy())
    markersRef.current = objects
      .map((object) =>
        createObjectMarker({
          mapglApi: mapglApiRef.current,
          map: mapRef.current,
          object,
          onClick: handleSelectObject,
        }),
      )
      .filter(Boolean)
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [mapReady, objects])

  const handleSelectObject = (object) => {
    setSelectedObject(object)
    if (mapRef.current && object.lat != null && object.lng != null) {
      mapRef.current.setCenter([object.lng, object.lat], { animate: true })
      mapRef.current.setZoom(15, { animate: true })
    }
  }

  const filteredObjects = useMemo(() => {
    const q = search.trim().toLowerCase()
    if (!q) return objects
    return objects.filter(
      (o) =>
        o.name?.toLowerCase().includes(q) ||
        o.address?.toLowerCase().includes(q) ||
        o.object_type?.toLowerCase().includes(q),
    )
  }, [objects, search])

  if (!mapKey) {
    return (
      <Alert
        type="info"
        showIcon
        icon={<InfoCircleOutlined />}
        message="Не задан VITE_2GIS_API_KEY"
        description="Добавьте ключ 2GIS в .env, чтобы отобразить карту."
      />
    )
  }

  return (
    <div
      style={{
        display: 'flex',
        flexDirection: isMobile ? 'column' : 'row',
        gap: 0,
        height: isMobile ? 'auto' : 'calc(100vh - 180px)',
        minHeight: isMobile ? 420 : 560,
        borderRadius: 12,
        overflow: 'hidden',
        border: '1px solid #e5e7eb',
        boxShadow: '0 4px 16px rgba(0,0,0,0.08)',
      }}
    >
      {isMobile && (
        <div style={{ padding: 12, borderBottom: '1px solid #f0f0f0', background: '#fff' }}>
          <Segmented
            block
            value={mobileView}
            options={[
              { value: 'list', label: 'Список' },
              { value: 'map', label: 'Карта' },
            ]}
            onChange={setMobileView}
          />
        </div>
      )}

      {/* Боковая панель */}
      <div
        style={{
          width: isMobile ? '100%' : 320,
          display: isMobile && mobileView !== 'list' ? 'none' : 'flex',
          flexShrink: 0,
          flexDirection: 'column',
          background: '#fff',
          borderRight: isMobile ? 'none' : '1px solid #e5e7eb',
          borderBottom: isMobile ? '1px solid #e5e7eb' : 'none',
          minHeight: isMobile ? 320 : 'auto',
        }}
      >

        {/* Поиск */}
        <div style={{ padding: '12px 12px 8px' }}>
          <Input
            prefix={<SearchOutlined style={{ color: '#9ca3af' }} />}
            placeholder="Поиск по названию или адресу..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            allowClear
            size="middle"
          />
        </div>

        {/* Список объектов */}
        <div style={{ flex: 1, overflowY: 'auto' }}>
          {loading ? (
            <div style={{ padding: 24, textAlign: 'center' }}>
              <Spin tip="Загрузка объектов..." />
            </div>
          ) : error ? (
            <Alert type="error" message={error} style={{ margin: 12 }} />
          ) : filteredObjects.length === 0 ? (
            <Empty description="Объекты не найдены" style={{ margin: 24 }} image={Empty.PRESENTED_IMAGE_SIMPLE} />
          ) : (
            <List
              dataSource={filteredObjects}
              renderItem={(obj) => {
                const isSelected = selectedObject?.id === obj.id
                const hasCoords = obj.lat != null && obj.lng != null
                return (
                  <List.Item
                    key={obj.id}
                    style={{
                      padding: '10px 14px',
                      cursor: 'pointer',
                      background: isSelected ? '#f0f9f4' : 'transparent',
                      borderLeft: isSelected ? '3px solid #2d7a4f' : '3px solid transparent',
                      transition: 'background 0.15s',
                    }}
                    onClick={() => handleSelectObject(obj)}
                  >
                    <div style={{ width: '100%' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: 6, marginBottom: 2 }}>
                        <EnvironmentOutlined style={{ color: hasCoords ? '#2d7a4f' : '#d1d5db', fontSize: 13 }} />
                        <Typography.Text strong style={{ fontSize: 13, lineHeight: 1.4 }}>
                          {obj.name}
                        </Typography.Text>
                      </div>
                      {obj.address ? (
                        <Typography.Text type="secondary" style={{ fontSize: 12 }}>
                          {obj.address}
                        </Typography.Text>
                      ) : null}
                      <div style={{ marginTop: 4, display: 'flex', gap: 4, flexWrap: 'wrap' }}>
                        {obj.object_type ? <Tag style={{ fontSize: 11, margin: 0 }}>{obj.object_type}</Tag> : null}
                        {!hasCoords ? <Tag color="warning" style={{ fontSize: 11, margin: 0 }}>Без координат</Tag> : null}
                      </div>
                    </div>
                  </List.Item>
                )
              }}
            />
          )}
        </div>

        {/* Счетчик */}
        {!loading && (
          <div style={{ padding: '8px 14px', borderTop: '1px solid #f0f0f0', background: '#fafafa' }}>
            <Typography.Text type="secondary" style={{ fontSize: 12 }}>
              Объектов: <Badge count={filteredObjects.length} showZero color="#2d7a4f" style={{ fontSize: 11 }} />
            </Typography.Text>
          </div>
        )}
      </div>

      {/* Правая часть: карта + попап */}
      <div
        style={{
          flex: 1,
          display: isMobile && mobileView !== 'map' ? 'none' : 'flex',
          flexDirection: 'column',
          position: 'relative',
          minHeight: isMobile ? 380 : 'auto',
        }}
      >
        {/* Индикатор загрузки карты */}
        {!mapReady && (
          <div style={{ position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', background: '#f9fafb', zIndex: 10 }}>
            <Spin size="large" tip="Загрузка карты..." />
          </div>
        )}

        {/* Контейнер карты */}
        <div ref={containerRef} style={{ flex: 1, width: '100%' }} />

        {/* Попап выбранного объекта */}
        {selectedObject && (
          <div style={{ position: 'absolute', bottom: 16, left: 16, right: 16, background: '#fff', borderRadius: 10, padding: '14px 16px', boxShadow: '0 4px 20px rgba(0,0,0,0.15)', display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 12 }}>
            <div style={{ flex: 1, minWidth: 0 }}>
              <Typography.Title level={5} style={{ margin: 0, fontSize: 15, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                <EnvironmentOutlined style={{ color: '#2d7a4f', marginRight: 6 }} />
                {selectedObject.name}
              </Typography.Title>
              {selectedObject.address ? (
                <Typography.Text type="secondary" style={{ fontSize: 13 }}>{selectedObject.address}</Typography.Text>
              ) : null}
            </div>
            <div style={{ display: 'flex', gap: 8, flexShrink: 0 }}>
              <Button size="small" onClick={() => setSelectedObject(null)}>✕</Button>
              <Button
                type="primary"
                size="small"
                style={{ background: '#2d7a4f', borderColor: '#2d7a4f' }}
                onClick={() => navigate(`/complaint?object_id=${selectedObject.id}`)}
              >
                Оставить жалобу
              </Button>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

export default MapContainer
