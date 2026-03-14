import { useState, useRef, useEffect } from 'react'
import { sendChatMessage } from '../services/api'

// TypeWriter component for animated text
function TypeWriter({ text, speed = 15, onComplete }) {
    const [displayedText, setDisplayedText] = useState('')
    const [isComplete, setIsComplete] = useState(false)

    useEffect(() => {
        if (!text) return

        setDisplayedText('')
        setIsComplete(false)
        let currentIndex = 0

        const typeInterval = setInterval(() => {
            if (currentIndex < text.length) {
                setDisplayedText(text.slice(0, currentIndex + 1))
                currentIndex++
            } else {
                clearInterval(typeInterval)
                setIsComplete(true)
                onComplete?.()
            }
        }, speed)

        return () => clearInterval(typeInterval)
    }, [text, speed])

    return (
        <span className={`typewriter-text ${isComplete ? 'complete' : 'typing'}`}>
            {displayedText}
            {!isComplete && <span className="cursor">|</span>}
        </span>
    )
}

export default function ChatBot({ isOpen, onToggle, district, isFullWidth = false }) {
    const [messages, setMessages] = useState([
        {
            id: 1,
            type: 'bot',
            content: `Hello! I'm GuideWell AI, your groundwater assistant. I can help you understand water levels, safety, and conservation in ${district || 'your area'}. What would you like to know?`,
            isTyping: false,
            isNew: false
        }
    ])
    const [input, setInput] = useState('')
    const [isLoading, setIsLoading] = useState(false)
    const [currentlyTypingId, setCurrentlyTypingId] = useState(null)
    const [lastDetectedLocation, setLastDetectedLocation] = useState(null)
    const messagesEndRef = useRef(null)

    const suggestions = [
        "Is groundwater safe here?",
        "Can I dig a borewell?",
        "How to save groundwater?",
        `What is the water level in ${district}?`
    ]

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
    }

    // Removed auto-scroll - users can scroll manually if needed

    const handleTypingComplete = (messageId) => {
        setMessages(prev => prev.map(msg =>
            msg.id === messageId ? { ...msg, isTyping: false, isNew: false } : msg
        ))
        setCurrentlyTypingId(null)
    }

    const handleSend = async (text = input) => {
        if (!text.trim() || isLoading) return

        const userMessage = {
            id: Date.now(),
            type: 'user',
            content: text.trim(),
            isNew: false
        }

        setMessages(prev => [...prev, userMessage])
        setInput('')
        setIsLoading(true)

        try {
            const response = await sendChatMessage(text, lastDetectedLocation, district)

            if (response.detected_location) {
                setLastDetectedLocation(response.detected_location)
            }

            const botMessageId = Date.now() + 1
            const botMessage = {
                id: botMessageId,
                type: 'bot',
                content: response.response || "I'm sorry, I couldn't process that request. Please try again.",
                isTyping: true,
                isNew: true
            }

            setMessages(prev => [...prev, botMessage])
            setCurrentlyTypingId(botMessageId)
        } catch (error) {
            console.error('Chat error:', error)

            // Fallback response
            const fallbackResponse = getFallbackResponse(text, district)
            const botMessageId = Date.now() + 1
            const botMessage = {
                id: botMessageId,
                type: 'bot',
                content: fallbackResponse,
                isTyping: true,
                isNew: true
            }
            setMessages(prev => [...prev, botMessage])
            setCurrentlyTypingId(botMessageId)
        } finally {
            setIsLoading(false)
        }
    }

    const handleKeyPress = (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault()
            handleSend()
        }
    }

    const handleSuggestionClick = (suggestion) => {
        handleSend(suggestion)
    }

    // Popup toggle button when closed (only for popup mode)
    if (!isFullWidth && !isOpen) {
        return (
            <button className="chatbot-toggle" onClick={onToggle} aria-label="Open chat">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" />
                </svg>
            </button>
        )
    }

    // Full-width chat interface
    return (
        <div className={`chatbot-container ${isFullWidth ? 'full-width' : 'popup'}`}>
            {/* Header - only show for popup mode */}
            {!isFullWidth && (
                <div className="chat-header">
                    <div className="chat-header-info">
                        <div className="chat-avatar">
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                                <path d="M12 2C12 2 6 8.5 6 13a6 6 0 0 0 12 0c0-4.5-6-11-6-11z" />
                                <circle cx="12" cy="13" r="2" fill="currentColor" />
                            </svg>
                        </div>
                        <div className="chat-header-text">
                            <h3>GuideWell AI</h3>
                            <p>Ask me about groundwater</p>
                        </div>
                    </div>
                    <button className="chat-close" onClick={onToggle} aria-label="Close chat">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                            <path d="M18 6L6 18M6 6l12 12" />
                        </svg>
                    </button>
                </div>
            )}

            <div className="chat-messages">
                {messages.map(message => (
                    <div key={message.id} className={`chat-message ${message.type}`}>
                        <div className={`message-avatar ${message.type}`}>
                            {message.type === 'bot' ? (
                                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                                    <path d="M12 2C12 2 6 8.5 6 13a6 6 0 0 0 12 0c0-4.5-6-11-6-11z" />
                                </svg>
                            ) : (
                                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                                    <circle cx="12" cy="8" r="4" />
                                    <path d="M20 21a8 8 0 1 0-16 0" />
                                </svg>
                            )}
                        </div>
                        <div className="message-content">
                            {message.type === 'bot' && message.isNew && message.isTyping ? (
                                <TypeWriter
                                    text={message.content}
                                    speed={12}
                                    onComplete={() => handleTypingComplete(message.id)}
                                />
                            ) : (
                                message.content
                            )}
                        </div>
                    </div>
                ))}

                {isLoading && (
                    <div className="chat-message bot">
                        <div className="message-avatar bot">
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                                <path d="M12 2C12 2 6 8.5 6 13a6 6 0 0 0 12 0c0-4.5-6-11-6-11z" />
                            </svg>
                        </div>
                        <div className="typing-indicator">
                            <span className="typing-dot"></span>
                            <span className="typing-dot"></span>
                            <span className="typing-dot"></span>
                        </div>
                    </div>
                )}

                <div ref={messagesEndRef} />
            </div>

            {!isLoading && !currentlyTypingId && messages.length < 3 && (
                <div className="chat-suggestions">
                    {suggestions.map((suggestion, index) => (
                        <button
                            key={index}
                            className="suggestion-chip"
                            onClick={() => handleSuggestionClick(suggestion)}
                        >
                            {suggestion}
                        </button>
                    ))}
                </div>
            )}

            <div className="chat-input-container">
                <div className="chat-input-wrapper">
                    <input
                        type="text"
                        className="chat-input"
                        placeholder="Ask about groundwater..."
                        value={input}
                        onChange={(e) => setInput(e.target.value)}
                        onKeyPress={handleKeyPress}
                        disabled={isLoading || currentlyTypingId}
                    />
                    <button
                        className="chat-send"
                        onClick={() => handleSend()}
                        disabled={!input.trim() || isLoading || currentlyTypingId}
                        aria-label="Send message"
                    >
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                            <path d="M22 2L11 13M22 2l-7 20-4-9-9-4 20-7z" />
                        </svg>
                    </button>
                </div>
            </div>
        </div>
    )
}

// Fallback responses when API is unavailable
function getFallbackResponse(query, district) {
    const queryLower = query.toLowerCase()

    if (queryLower.includes('safe') || queryLower.includes('drink')) {
        return `Based on my data for ${district || 'your area'}, water quality varies by location. Generally, groundwater with pH between 6.5-8.5 and marked "Good" quality is safe. However, I recommend getting water tested before drinking directly from borewells. Municipal treated water is always the safest choice.`
    }

    if (queryLower.includes('borewell') || queryLower.includes('dig') || queryLower.includes('well')) {
        return `Before digging a borewell in ${district || 'your area'}:

1. Check local groundwater status - if marked "Critical" or "Over-Exploited", avoid new borewells
2. Get permission from local authorities
3. Maintain minimum 200m distance from existing borewells
4. Consider rainwater harvesting as an alternative

Would you like tips on water conservation instead?`
    }

    if (queryLower.includes('improve') || queryLower.includes('save') || queryLower.includes('conservation')) {
        return `Here are ways to improve groundwater in ${district || 'your area'}:

🏠 **At Home:**
• Install rooftop rainwater harvesting
• Create percolation pits
• Fix leaking taps

🌳 **Community:**
• Revive local water bodies
• Plant trees in catchment areas
• Form water conservation groups

Even small actions help when done together!`
    }

    if (queryLower.includes('level') || queryLower.includes('depth') || queryLower.includes('reduced')) {
        return `Groundwater depletion happens due to:

• **Over-extraction** - More pumping than natural recharge
• **Urbanization** - Concrete prevents water seepage
• **Climate change** - Irregular rainfall patterns
• **Agriculture** - Water-intensive crops

The solution is a combination of reducing extraction and increasing recharge through rainwater harvesting.`
    }

    return `I understand you're asking about groundwater in ${district || 'your area'}. 

I can help with:
• 💧 Water safety and quality
• 🔧 Borewell guidelines
• 📊 Water level trends
• 🌱 Conservation tips

Could you please rephrase your question, or ask about one of these topics?`
}
