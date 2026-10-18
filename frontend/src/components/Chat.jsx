import { useEffect, useRef, useState } from 'react'

function Chat() {
  const [message, setMessage] = useState('')
  const [messages, setMessages] = useState([])
  const [loading, setLoading] = useState(false)

  const messagesEndRef = useRef(null)

  const suggestedQuestions = [
    'How do I reset my password?',
    'How do I connect Google Calendar?',
    'What is included in the Pro plan?',
  ]

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: 'smooth',
    })
  }, [messages, loading])

  async function sendMessage(question) {
    const cleanQuestion = question.trim()

    if (!cleanQuestion || loading) {
      return
    }

    const userMessage = {
      id: Date.now(),
      text: cleanQuestion,
      sender: 'user',
      sources: [],
      handoff: false,
    }

    setMessages((currentMessages) => [
      ...currentMessages,
      userMessage,
    ])

    setMessage('')
    setLoading(true)

    try {
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message: cleanQuestion,
        }),
      })

      if (!response.ok) {
        throw new Error('Backend request failed')
      }

      const data = await response.json()

      const botMessage = {
        id: Date.now() + 1,
        text:
          data.answer ||
          "I can't answer this reliably. I'll hand this over to human support.",
        sender: 'bot',
        sources: data.sources || [],
        handoff: data.route === 'handoff',
      }

      setMessages((currentMessages) => [
        ...currentMessages,
        botMessage,
      ])
    } catch (error) {
      console.error(error)

      const errorMessage = {
        id: Date.now() + 1,
        text: 'Sorry, I could not connect to the support service.',
        sender: 'bot',
        sources: [],
        handoff: false,
        error: true,
      }

      setMessages((currentMessages) => [
        ...currentMessages,
        errorMessage,
      ])
    } finally {
      setLoading(false)
    }
  }

  function handleSend() {
    sendMessage(message)
  }

  return (
    <main className="chat">
      <div className="chat-topbar">
        <div className="assistant-identity">
          <div className="assistant-avatar">
            <span>✦</span>
          </div>

          <div>
            <strong>Plannly Assistant</strong>

            <div className="assistant-status">
              <span className="status-dot" />
              Ready to help
            </div>
          </div>
        </div>

        <div className="knowledge-label">
          <span>◈</span>
          Grounded in Help Center
        </div>
      </div>

      <div
        className={`messages ${
          messages.length === 0 ? 'messages-empty' : ''
        }`}
      >
        {messages.length === 0 && !loading ? (
          <div className="welcome-state">
            <div className="welcome-icon">
              <span>✦</span>
            </div>

            <span className="welcome-eyebrow">
              PLANNLY SUPPORT
            </span>

            <h2>How can I help you?</h2>

            <p>
              Ask me anything about your Plannly account,
              bookings, integrations, billing, or features.
            </p>

            <div className="suggested-questions">
              {suggestedQuestions.map((question) => (
                <button
                  key={question}
                  onClick={() => sendMessage(question)}
                  disabled={loading}
                >
                  <span className="suggestion-icon">→</span>
                  <span>{question}</span>
                </button>
              ))}
            </div>

            <div className="welcome-capabilities">
              <span>
                <span className="capability-dot" />
                Documentation search
              </span>

              <span>
                <span className="capability-dot" />
                Source citations
              </span>

              <span>
                <span className="capability-dot" />
                Safe handoff
              </span>
            </div>
          </div>
        ) : (
          <>
            <div className="conversation-start">
              <span>Conversation started</span>
            </div>

            {messages.map((item) => (
              <div
                key={item.id}
                className={
                  item.sender === 'user'
                    ? 'message-row user-row'
                    : 'message-row bot-row'
                }
              >
                {item.sender === 'bot' && (
                  <div className="message-avatar">
                    ✦
                  </div>
                )}

                <div
                  className={
                    item.sender === 'user'
                      ? 'user-message'
                      : item.error
                        ? 'error-message'
                        : item.handoff
                          ? 'handoff-message'
                          : 'bot-message'
                  }
                >
                  {item.handoff && (
                    <div className="handoff-header">
                      <div className="handoff-icon">
                        !
                      </div>

                      <div>
                        <strong>
                          Human assistance recommended
                        </strong>
                        <span>
                          This request needs additional support
                        </span>
                      </div>
                    </div>
                  )}

                  <div className="message-text">
                    {item.text}
                  </div>

                  {item.handoff && (
                    <div className="handoff-footer">
                      <span className="handoff-status-dot" />
                      Escalated to human support
                    </div>
                  )}

                  {item.sources.length > 0 && (
                    <div className="sources">
                      <div className="sources-heading">
                        <span>Referenced documentation</span>
                        <span>
                          {item.sources.length}{' '}
                          {item.sources.length === 1
                            ? 'source'
                            : 'sources'}
                        </span>
                      </div>

                      <div className="source-list">
                        {item.sources.map((source, index) => (
                          <a
                            key={index}
                            href={source.url}
                            target="_blank"
                            rel="noreferrer"
                          >
                            <div className="source-document-icon">
                              ▤
                            </div>

                            <div className="source-information">
                              <strong>{source.title}</strong>
                              <span>Plannly Help Center</span>
                            </div>

                            <span className="source-arrow">
                              ↗
                            </span>
                          </a>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              </div>
            ))}

            {loading && (
              <div className="message-row bot-row">
                <div className="message-avatar">
                  ✦
                </div>

                <div className="bot-message thinking-message">
                  <div className="thinking-icon">
                    <span>⌕</span>
                  </div>

                  <div className="thinking-content">
                    <strong>
                      Searching documentation
                    </strong>

                    <div className="thinking-status">
                      <span>
                        Finding the most relevant information
                      </span>

                      <div className="thinking-dots">
                        <span />
                        <span />
                        <span />
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            )}
          </>
        )}

        <div ref={messagesEndRef} />
      </div>

      <div className="composer-wrapper">
        <div className="input-area">
          <input
            type="text"
            placeholder="Ask anything about Plannly..."
            value={message}
            disabled={loading}
            onChange={(event) =>
              setMessage(event.target.value)
            }
            onKeyDown={(event) => {
              if (event.key === 'Enter') {
                handleSend()
              }
            }}
          />

          <button
            className="send-button"
            onClick={handleSend}
            disabled={loading || !message.trim()}
            aria-label="Send message"
          >
            {loading ? (
              <span className="button-loader" />
            ) : (
              <>
                <span>Send</span>
                <span className="send-icon">↑</span>
              </>
            )}
          </button>
        </div>

        <div className="composer-footer">
          <span>
            <span className="composer-shield">◇</span>
            Answers grounded in Plannly documentation
          </span>

          <span>Enter to send</span>
        </div>
      </div>
    </main>
  )
}

export default Chat