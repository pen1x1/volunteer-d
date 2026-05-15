import Markdown from 'react-markdown'
import remarkGfm from 'remark-gfm'

/**
 * Renders assistant chat text with GitHub-flavored Markdown.
 */
const ChatMarkdown = ({ content }) => (
  <div className="chat-markdown">
    <Markdown
      remarkPlugins={[remarkGfm]}
      components={{
        a: ({ href, children }) => (
          <a href={href} target="_blank" rel="noopener noreferrer">
            {children}
          </a>
        ),
        pre: ({ children }) => <pre className="chat-markdown-pre">{children}</pre>,
        code: ({ className, children, ...props }) => {
          const isBlock = Boolean(className)
          if (isBlock) {
            return (
              <code className={className} {...props}>
                {children}
              </code>
            )
          }
          return (
            <code className="chat-markdown-inline-code" {...props}>
              {children}
            </code>
          )
        },
      }}
    >
      {content}
    </Markdown>
  </div>
)

export default ChatMarkdown
