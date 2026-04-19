import { Card, List, Space, Typography } from 'antd'

const EntityCards = ({ dataSource, empty, title, renderFields, renderActions, loading }) => (
  <List
    loading={loading}
    dataSource={dataSource}
    locale={{ emptyText: empty }}
    renderItem={(item) => (
      <List.Item>
        <Card title={title(item)} size="small" style={{ width: '100%' }}>
          <Space direction="vertical" size={8} style={{ width: '100%' }}>
            {renderFields(item).map((field) => (
              <Typography.Paragraph key={field.label} style={{ marginBottom: 0 }}>
                <Typography.Text type="secondary">{field.label}: </Typography.Text>
                <Typography.Text>{field.value}</Typography.Text>
              </Typography.Paragraph>
            ))}
            {renderActions ? <Space wrap>{renderActions(item)}</Space> : null}
          </Space>
        </Card>
      </List.Item>
    )}
  />
)

export default EntityCards
