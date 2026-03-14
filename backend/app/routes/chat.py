"""
GuideWell AI - Chat API Routes
Endpoints for AI chatbot interactions
"""

from fastapi import APIRouter, HTTPException
from app.models.schemas import ChatRequest, ChatResponse
from app.services.chat_service import get_chat_service

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Send a message to the AI chatbot
    
    The chatbot uses RAG (Retrieval-Augmented Generation) to provide
    accurate, context-aware responses about groundwater.
    
    Args:
        request: ChatRequest with message and optional location context
    
    Returns:
        ChatResponse with AI-generated response and suggestions
    
    Example questions:
    - "Is groundwater safe in my area?"
    - "Can I dig a borewell here?"
    - "Why has water level reduced?"
    - "What can we do to improve groundwater?"
    """
    if not request.message.strip():
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty"
        )
    
    try:
        service = get_chat_service()
        response = await service.chat(request)
        return response
    except Exception as e:
        # Return a friendly error response instead of crashing
        return ChatResponse(
            response="I'm sorry, I encountered an error processing your question. "
                     "Please try again or rephrase your question.",
            context_used=False,
            suggestions=[
                "What is groundwater?",
                "Is groundwater safe to drink?",
                "How can I save groundwater?"
            ],
            sources=[]
        )


@router.get("/health")
async def chat_health():
    """
    Check if the chat service is healthy
    """
    service = get_chat_service()
    return {
        "status": "healthy",
        "rag_initialized": service._initialized,
        "has_vector_store": service.vector_store is not None,
        "has_llm": service.llm is not None
    }
