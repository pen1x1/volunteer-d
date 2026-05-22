const DEFAULT_FILENAME = 'download.bin'

const sanitizeFilename = (filename) => filename.replace(/[/\\?%*:|"<>]/g, '_').trim()

export const filenameFromContentDisposition = (headerValue) => {
  if (!headerValue) return DEFAULT_FILENAME
  const utf8Match = headerValue.match(/filename\*\s*=\s*UTF-8''([^;]+)/i)
  if (utf8Match?.[1]) return sanitizeFilename(decodeURIComponent(utf8Match[1]))

  const plainMatch = headerValue.match(/filename\s*=\s*"([^"]+)"|filename\s*=\s*([^;]+)/i)
  const value = plainMatch?.[1] || plainMatch?.[2]
  if (!value) return DEFAULT_FILENAME
  return sanitizeFilename(value)
}

export const downloadBlobResponse = (response, fallbackName) => {
  const contentDisposition = response?.headers?.['content-disposition']
  const filename = filenameFromContentDisposition(contentDisposition) || fallbackName || DEFAULT_FILENAME
  const blob = response?.data
  const blobUrl = window.URL.createObjectURL(blob)
  const anchor = document.createElement('a')
  anchor.href = blobUrl
  anchor.download = filename
  document.body.appendChild(anchor)
  anchor.click()
  document.body.removeChild(anchor)
  window.URL.revokeObjectURL(blobUrl)
}
