import api from './axios'

/**
 * @param {{ role: 'user' | 'assistant', content: string }[]} messages
 */
export const postAiChat = async (messages) => {
  const { data } = await api.post('/ai/chat', { messages })
  return data
}
