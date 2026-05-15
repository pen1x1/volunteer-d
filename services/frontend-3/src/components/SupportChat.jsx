import { CommentOutlined, SendOutlined } from '@ant-design/icons'
import { Button, Card, FloatButton, Input, Spin, Typography, message } from 'antd'
import { useCallback, useEffect, useRef, useState } from 'react'
import { postAiChat } from '../api/ai'
import ChatMarkdown from './ChatMarkdown'

const { Text } = Typography

function errorDetail(err) {
  const d = err.response?.data?.detail
  if (typeof d === 'string') return d
  if (Array.isArray(d) && d[0]?.msg) return d[0].msg
  return err.message || 'Не удалось отправить сообщение'
}

const SupportChat = () => {
  const [open, setOpen] = useState(false)
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  /** @type {[{ role: 'user' | 'assistant', content: string, failed?: boolean }]} */
  const [msgs, setMsgs] = useState(() => [])
  const listRef = useRef(null)

  const scrollBottom = useCallback(() => {
    const el = listRef.current
    if (el) el.scrollTop = el.scrollHeight
  }, [])

  useEffect(() => {
    scrollBottom()
  }, [msgs, open, scrollBottom])

  const send = async () => {
    const text = input.trim()
    if (!text || loading) return

    const nextUser = { role: 'user', content: text }
    const messagesForApi = [...msgs, nextUser].map(({ role, content }) => ({ role, content }))

    setInput('')
    setMsgs((prev) => [...prev, nextUser])
    setLoading(true)

    try {
      const { message: reply } = await postAiChat(messagesForApi)
      setMsgs((prev) => [...prev, { role: 'assistant', content: reply }])
    } catch (e) {
      message.error(errorDetail(e))
      setMsgs((prev) => prev.map((msg, index) => (index === prev.length - 1 ? { ...msg, failed: true } : msg)))
    } finally {
      setLoading(false)
    }
  }

  return (
    <>
      {open && (
        <Card
          title="Помощник"
          size="small"
          styles={{ body: { padding: 12 } }}
          style={{
            position: 'fixed',
            right: 24,
            bottom: 88,
            width: 360,
            maxWidth: 'calc(100vw - 48px)',
            zIndex: 1050,
            boxShadow: '0 8px 24px rgba(0,0,0,0.12)',
          }}
        >
          <Text type="secondary" style={{ display: 'block', marginBottom: 8 }}>
            Подсказки по карте, задачам, жалобам и регистрации. Задайте вопрос ниже.
          </Text>
          <div
            ref={listRef}
            style={{
              maxHeight: 300,
              overflowY: 'auto',
              marginBottom: 12,
              display: 'flex',
              flexDirection: 'column',
              gap: 8,
            }}
          >
            {msgs.map((m, i) => (
              <div
                key={`${i}-${m.content.slice(0, 24)}`}
                style={{
                  alignSelf: m.role === 'user' ? 'flex-end' : 'flex-start',
                  maxWidth: '90%',
                  padding: '8px 12px',
                  borderRadius: 10,
                  background: m.role === 'user' ? (m.failed ? '#fff1f0' : '#d9f0e3') : '#f0f0f0',
                  border: m.failed ? '1px solid #ffccc7' : 'none',
                }}
              >
                {m.role === 'assistant' ? (
                  <ChatMarkdown content={m.content} />
                ) : (
                  <Text style={{ whiteSpace: 'pre-wrap', wordBreak: 'break-word' }}>
                    {m.content}
                  </Text>
                )}
                {m.failed ? (
                  <Text type="danger" style={{ display: 'block', marginTop: 4, fontSize: 12 }}>
                    (не отправлено)
                  </Text>
                ) : null}
              </div>
            ))}
            {loading && (
              <div style={{ alignSelf: 'center' }}>
                <Spin size="small" />
              </div>
            )}
          </div>
          <Input.TextArea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ваш вопрос…"
            autoSize={{ minRows: 2, maxRows: 4 }}
            onPressEnter={(e) => {
              if (!e.shiftKey) {
                e.preventDefault()
                send()
              }
            }}
            disabled={loading}
          />
          <Button
            type="primary"
            icon={<SendOutlined />}
            block
            style={{ marginTop: 8 }}
            loading={loading}
            onClick={send}
            disabled={!input.trim()}
          >
            Отправить
          </Button>
        </Card>
      )}
      <FloatButton
        icon={<CommentOutlined />}
        type="primary"
        style={{ right: 24, bottom: 24 }}
        tooltip={open ? 'Закрыть чат' : 'Помощник'}
        onClick={() => setOpen((v) => !v)}
      />
    </>
  )
}

export default SupportChat
