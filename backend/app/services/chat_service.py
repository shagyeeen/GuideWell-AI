"""
GuideWell AI - AI Chat Service
RAG-based chatbot for groundwater Q&A
"""

import os
import re
import logging
from typing import Optional, List, Dict, Any
from pathlib import Path

from app.config import settings
from app.models.schemas import ChatRequest, ChatResponse
from app.services.groundwater_service import get_groundwater_service

logger = logging.getLogger(__name__)

# Knowledge base for rule-based fallback
GROUNDWATER_KNOWLEDGE = {
    "what is groundwater": """
Groundwater is water that exists underground in saturated zones beneath the land surface. 
It fills the spaces between soil particles and rocks, and is a vital source of drinking water 
for millions of people. In India, about 85% of rural drinking water comes from groundwater.
""",
    
    "safe groundwater": """
For groundwater to be considered 'Safe':
• Water level should be less than 10 mbgl (meters below ground level)
• Extraction should not exceed natural recharge
• pH should be between 6.5-8.5
• No contamination from industries or sewage

Your area can maintain safe groundwater through rainwater harvesting and reducing borewell usage.
""",

    "borewell": """
Before digging a borewell, consider:
1. Check local groundwater status - avoid areas marked 'Critical' or 'Over-Exploited'
2. Get permission from local authorities
3. Maintain minimum distance (200m) from existing borewells
4. Preferred depth depends on local aquifer - consult experts
5. Consider alternatives like rainwater harvesting first

If your area shows 'Over-Exploited' status, digging new borewells may worsen the situation.
""",

    "water level reduced": """
Common reasons for groundwater depletion:
1. Over-extraction: Too many borewells pumping more than natural recharge
2. Urbanization: Concrete surfaces prevent rainwater from seeping into ground
3. Climate change: Irregular rainfall patterns affecting recharge
4. Deforestation: Trees help water infiltrate into soil
5. Agriculture: High water-intensive crops depleting aquifers

What you can do:
- Install rainwater harvesting systems
- Use water-efficient fixtures
- Recharge existing wells during monsoon
""",

    "improve groundwater": """
Steps to improve groundwater in your area:

Individual Actions:
1. Install rooftop rainwater harvesting
2. Create percolation pits in your compound
3. Reduce water wastage
4. Fix leaking taps and pipes
5. Use bucket instead of running water

Community Actions:
1. Construct check dams and farm ponds
2. Revive traditional water bodies (tanks, lakes)
3. Afforestation in catchment areas
4. Avoid contamination from sewage/chemicals
5. Form water user associations

Even small actions make a big difference when done collectively!
""",

    "ph level": """
pH measures how acidic or alkaline water is:
• pH 7 is neutral (ideal for drinking)
• Below 7 is acidic - may corrode pipes
• Above 7 is alkaline - may cause scaling

For drinking water:
• Safe pH range: 6.5 to 8.5
• Ideal pH: 7.0 to 7.5

If pH is outside safe range, water treatment may be needed.
""",

    "monsoon": """
Monsoon is crucial for groundwater recharge:
• July-September rainfall replenishes aquifers
• Good monsoon can improve water levels by 2-5 meters
• Delayed or deficit monsoon leads to drought conditions

To maximize monsoon recharge:
1. Clean and de-silt existing wells before monsoon
2. Ensure rainwater harvesting systems are functional
3. Create temporary barriers to slow water runoff
4. Do not pump water during monsoon to allow aquifer recovery
""",

    "over-exploited": """
'Over-Exploited' areas have critical groundwater situation:
• Extraction exceeds natural recharge
• Water levels declining year after year
• May lead to permanent aquifer damage

If your area is Over-Exploited:
1. Immediately reduce groundwater extraction
2. Switch to rainwater harvesting
3. Use tanker water or municipal supply
4. Avoid digging new borewells (may be illegal)
5. Report illegal extraction to authorities

This is a serious situation requiring community-wide action.
"""
}


def get_context_from_location(district: str) -> str:
    """Get groundwater context for a specific location"""
    service = get_groundwater_service()
    summary = service.get_district_summary(district)
    
    if not summary:
        return ""
    
    context = f"""Current groundwater situation in {district}:
- Average water level: {summary.avg_water_level} mbgl
- Status: {summary.status.label} ({summary.status.color} zone)
- Water quality: Mostly {summary.dominant_quality.value}
- Total monitored locations: {summary.total_locations}
- {summary.status.description}"""
    return context.strip()


def get_location_with_fallback(place_name: str) -> dict:
    """
    Get location data with fallback to nearest known location.
    Returns dict with context, district, is_exact, and optional message.
    """
    service = get_groundwater_service()
    
    # First try to find the location
    result = service.find_nearest_known_location(place_name)
    
    if not result.get("found"):
        return {
            "context": "",
            "district": None,
            "is_exact": False,
            "message": result.get("message", f"No data available for '{place_name}'")
        }
    
    location_data = result.get("location_data")
    district = result.get("district")
    is_exact = result.get("is_exact", False)
    nearby_message = result.get("message")
    
    # Build context from the found location
    if location_data:
        context = f"""Current groundwater situation in {location_data.location}, {district}:
- Water level: {location_data.water_level_mbgl} mbgl
- Status: {location_data.status.label} ({location_data.status.color} zone)
- Water quality: {location_data.quality.value}
- pH Level: {location_data.ph if location_data.ph else 'Not measured'}
- {location_data.status.description}"""
        return {
            "context": context.strip(),
            "district": district,
            "is_exact": is_exact,
            "message": nearby_message,
            "location_data": location_data
        }
    else:
        # Fallback to district summary
        context = get_context_from_location(district)
    
    return {
        "context": context,
        "district": district,
        "is_exact": is_exact,
        "message": nearby_message,
        "location_data": location_data
    }


def find_best_knowledge_match(query: str) -> Optional[str]:
    """Find the best matching knowledge entry"""
    query_lower = query.lower()
    
    # Skip generic knowledge matching if asking about specific location's water level
    # This allows the location-specific context to be the main response
    location_water_level_keywords = ["water level in", "waterlevel in", "level in"]
    if any(kw in query_lower for kw in location_water_level_keywords):
        return None  # Let the location context handle this
    
    # Keywords to match
    keyword_mapping = {
        "what is groundwater": ["what is groundwater", "explain groundwater", "define groundwater"],
        "safe groundwater": ["is it safe", "safe to drink", "drinking safe", "safe groundwater", "groundwater safe"],
        "borewell": ["borewell", "bore well", "dig well", "new well", "drilling"],
        "water level reduced": ["why reduced", "why is water", "declining", "going down", "less water", "depleted", "why water level"],
        "improve groundwater": ["improve", "recharge", "increase water", "conservation", "save water", "what can we do"],
        "ph level": ["ph", "acidic", "alkaline", "water quality"],
        "monsoon": ["monsoon", "rain", "rainy", "rainfall"],
        "over-exploited": ["over exploit", "overexploit", "critical", "danger", "emergency"]
    }
    
    for knowledge_key, keywords in keyword_mapping.items():
        if any(kw in query_lower for kw in keywords):
            return GROUNDWATER_KNOWLEDGE.get(knowledge_key)
    
    return None


def generate_suggestions(query: str) -> List[str]:
    """Generate follow-up question suggestions"""
    suggestions = [
        "What is the groundwater status in my area?",
        "How can I improve groundwater in my community?",
        "Is it safe to dig a borewell here?",
        "What causes groundwater depletion?",
        "How does monsoon affect groundwater?"
    ]
    
    # Filter out suggestions similar to the current query
    query_lower = query.lower()
    filtered = [s for s in suggestions if not any(word in s.lower() for word in query_lower.split() if len(word) > 4)]
    
    return filtered[:3]


class ChatService:
    """AI Chatbot service with RAG capabilities"""
    
    def __init__(self):
        self.vector_store = None
        self.llm = None
        self.qa_chain = None
        self._initialized = False
        self._initialize()
    
    def _initialize(self):
        """Initialize the RAG components"""
        try:
            # Try to initialize vector store and LLM
            self._init_vector_store()
            self._init_llm()
            
            if self.vector_store and self.llm:
                self._init_qa_chain()
                self._initialized = True
                logger.info("Chat service fully initialized with RAG")
            else:
                logger.info("Using fallback rule-based chat")
                
        except Exception as e:
            logger.warning(f"Could not initialize RAG components: {e}")
            logger.info("Using fallback rule-based chat")
    
    def _init_vector_store(self):
        """Initialize ChromaDB vector store"""
        try:
            from langchain_chroma import Chroma
            from langchain_huggingface import HuggingFaceEmbeddings
            
            persist_dir = Path(settings.chroma_persist_dir)
            
            # Create embeddings
            embeddings = HuggingFaceEmbeddings(
                model_name=settings.embedding_model
            )
            
            if persist_dir.exists():
                # Load existing vector store
                self.vector_store = Chroma(
                    persist_directory=str(persist_dir),
                    embedding_function=embeddings
                )
                logger.info("Loaded existing vector store")
            else:
                # Create new vector store with groundwater knowledge
                self.vector_store = self._create_vector_store(embeddings, persist_dir)
                logger.info("Created new vector store")
                
        except ImportError as e:
            logger.warning(f"Vector store dependencies not available: {e}")
        except Exception as e:
            logger.error(f"Error initializing vector store: {e}")
    
    def _create_vector_store(self, embeddings, persist_dir: Path):
        """Create vector store from knowledge base"""
        from langchain_chroma import Chroma
        from langchain_core.documents import Document
        
        # Convert knowledge base to documents
        documents = []
        for topic, content in GROUNDWATER_KNOWLEDGE.items():
            documents.append(Document(
                page_content=content.strip(),
                metadata={"topic": topic, "source": "knowledge_base"}
            ))
        
        # Add data-driven documents
        service = get_groundwater_service()
        for district in service.get_districts():
            summary = service.get_district_summary(district)
            if summary:
                doc_content = f"""
                Groundwater information for {district}:
                - Average water level: {summary.avg_water_level} mbgl
                - Status: {summary.status.label}
                - Water quality: {summary.dominant_quality.value}
                - Scenario: {summary.dominant_scenario.value}
                - Total monitoring locations: {summary.total_locations}
                """
                documents.append(Document(
                    page_content=doc_content.strip(),
                    metadata={"district": district, "source": "groundwater_data"}
                ))
        
        persist_dir.mkdir(parents=True, exist_ok=True)
        
        return Chroma.from_documents(
            documents=documents,
            embedding=embeddings,
            persist_directory=str(persist_dir)
        )
    
    def _init_llm(self):
        """Initialize LLM (LlamaCpp, Gemini, or Ollama)"""
        # Try LlamaCpp first (local GGUF model)
        if settings.llamacpp_model_path:
            try:
                from langchain_community.llms import LlamaCpp
                
                logger.info(f"Loading LlamaCpp model from: {settings.llamacpp_model_path}")
                self.llm = LlamaCpp(
                    model_path=settings.llamacpp_model_path,
                    n_ctx=settings.llamacpp_n_ctx,
                    n_gpu_layers=settings.llamacpp_n_gpu_layers,
                    temperature=settings.temperature,
                    max_tokens=settings.max_tokens,
                    verbose=False
                )
                logger.info("Initialized LlamaCpp LLM successfully!")
                return
            except Exception as e:
                logger.warning(f"Could not initialize LlamaCpp: {e}")
        
        # Try Gemini
        if settings.gemini_api_key:
            try:
                import google.generativeai as genai
                genai.configure(api_key=settings.gemini_api_key)
                self.llm = genai.GenerativeModel(settings.gemini_model)
                logger.info("Initialized Gemini LLM")
                return
            except Exception as e:
                logger.warning(f"Could not initialize Gemini: {e}")
        
        # Try Ollama
        try:
            from langchain_ollama import OllamaLLM
            self.llm = OllamaLLM(
                model=settings.ollama_model,
                base_url=settings.ollama_base_url,
                temperature=settings.temperature
            )
            # Test connection
            logger.info("Initialized Ollama LLM")
        except Exception as e:
            logger.warning(f"Could not initialize Ollama: {e}")
    
    def _init_qa_chain(self):
        """Initialize RetrievalQA chain"""
        if not self.vector_store or not self.llm:
            return
        
        try:
            # Try importing RetrievalQA from different locations
            try:
                from langchain.chains import RetrievalQA
            except ImportError:
                from langchain_community.chains import RetrievalQA
            
            self.qa_chain = RetrievalQA.from_chain_type(
                llm=self.llm,
                chain_type="stuff",
                retriever=self.vector_store.as_retriever(
                    search_kwargs={"k": settings.retrieval_k}
                ),
                return_source_documents=True
            )
            logger.info("Initialized QA chain")
        except Exception as e:
            logger.error(f"Error initializing QA chain: {e}")
    
    def _clean_response(self, text: str) -> str:
        """Clean up LLM response - remove markdown formatting and emojis"""
        # Remove bold formatting
        text = text.replace("**", "")
        
        # Remove emojis
        text = text.encode('ascii', 'ignore').decode('ascii')
        
        # Remove code blocks
        text = re.sub(r'```.*?```', '', text, flags=re.DOTALL)
        
        # Remove common prefixes
        prefixes = [
            r'Helpful Answer:\s*',
            r'Answer:\s*',
            r'Response:\s*',
            r'AI:\s*',
        ]
        for prefix in prefixes:
            text = re.sub(prefix, '', text, flags=re.IGNORECASE)
        
        return text.strip()
    
    def _extract_district_from_query(self, query: str) -> Optional[str]:
        """Extract district name from user's query"""
        service = get_groundwater_service()
        districts = service.get_districts()
        
        query_lower = query.lower()
        
        # Check if any district is mentioned in the query
        for district in districts:
            if district.lower() in query_lower:
                return district
        
        return None
    
    def _extract_place_from_query(self, query: str) -> Optional[str]:
        """Extract any place name from query using more precise patterns"""
        query_lower = query.lower().strip()
        
        # 1. Skip if query uses pronouns (referring to previous context)
        # e.g., "what is its level", "tell me about that area"
        pronouns = [r"\bits\b", r"\bit\b", r"\bthat\b", r"\bthis\b", r"\bregion\b", r"\barea\b"]
        if any(re.search(p, query_lower) for p in pronouns) and " in " not in query_lower:
            return None
            
        # 2. Extract text after prepositions
        patterns = [
            r"in\s+([a-zA-Z\s]+)",
            r"at\s+([a-zA-Z\s]+)",
            r"near\s+([a-zA-Z\s]+)",
            r"around\s+([a-zA-Z\s]+)",
            r"for\s+([a-zA-Z\s]+)",
            r"status\s+of\s+([a-zA-Z\s]+)",
            r"level\s+of\s+([a-zA-Z\s]+)"
        ]
        
        # Words that are definitely NOT place names
        ignore_words = {
            "the", "my", "your", "its", "it", "this", "that", "those",
            "water", "well", "borewell", "level", "status", "quality",
            "drinking", "drinkable", "safe", "good", "poor", "bad",
            "current", "latest", "historical", "trend", "data", "report"
        }
        
        for p in patterns:
            match = re.search(p, query_lower)
            if match:
                extracted = match.group(1).strip()
                words = extracted.split()
                if not words: continue
                
                # Take the first word and check if it's junk
                candidate = words[0].strip()
                if candidate not in ignore_words and len(candidate) > 2:
                    return candidate
        
        # 3. Handle short queries starting with a place name (e.g., "Melur water level")
        words = query_lower.split()
        if len(words) >= 2:
            first_word = words[0].strip()
            # Common groundwater keywords that follow a place name
            gw_indicators = ["water", "level", "status", "quality", "data", "stats", "borewell"]
            if first_word not in ignore_words and len(first_word) > 2:
                # If first word is followed by a known indicator
                if any(indicator in query_lower[len(first_word):] for indicator in gw_indicators):
                    return first_word
        
        return None
    
    async def chat(self, request: ChatRequest) -> ChatResponse:
        """Process a chat message and return response"""
        query = request.message.strip()
        
        # 1. Try to extract district from the query first
        detected_district = self._extract_district_from_query(query)
        
        # 2. Also try to extract any place name for fallback
        detected_place = self._extract_place_from_query(query) if not detected_district else None
        
        # 3. Contextual District Selection
        # If no place is detected in the current query, we rely on the request context
        district = detected_district or request.district or "Coimbatore"
        location_context = ""
        nearby_message = None
        
        # 4. Location Context Resolution
        current_location = detected_place or request.location
        if detected_place and not detected_district:
            # New place mentioned but not a district (e.g., "Madukkarai")
            fallback_result = get_location_with_fallback(detected_place)
            if fallback_result.get("found"):
                location_context = fallback_result["context"]
                district = fallback_result.get("district", district)
                nearby_message = fallback_result.get("message")
                current_location = fallback_result.get("nearby_place") or detected_place
        else:
            # Using either detected district or the one from request (persistent context)
            location_context = get_context_from_location(district)
            if request.location and not detected_place and not detected_district:
                # If specific location context was provided by frontend, try that
                fallback_result = get_location_with_fallback(request.location)
                if fallback_result.get("found"):
                    location_context = fallback_result["context"]
                    district = fallback_result.get("district", district)
                    nearby_message = fallback_result.get("message")
                    current_location = request.location
        
        # For water level queries with location data, respond directly with data (skip LLM)
        query_lower = query.lower()
        is_water_level_query = any(kw in query_lower for kw in ["water level", "waterlevel", "level in", "depth in", "groundwater in", "status in"])
        
        if is_water_level_query and location_context:
            # Build response with nearby message if applicable
            prefix = ""
            if nearby_message:
                prefix = f"NOTICE: {nearby_message}\n\n"
            
            water_level_response = f"""{prefix}Groundwater Status in {district}:
{location_context}

TIPS:
- Water levels below 10 mbgl are generally considered safe
- Levels above 15 mbgl indicate stress on groundwater resources
- Regular monitoring helps track seasonal changes

Ask me about borewell digging, water safety, or conservation tips!"""
            
            return ChatResponse(
                response=water_level_response,
                context_used=True,
                detected_location=current_location,
                suggestions=generate_suggestions(query),
                sources=["groundwater_data", "CGWB"]
            )
        
        # Try RAG-based response first
        if self.qa_chain:
            try:
                enhanced_query = f"{query}\n\nContext: {location_context}" if location_context else query
                result = self.qa_chain.invoke({"query": enhanced_query})
                
                response_text = result.get("result", "")
                sources = [doc.metadata.get("source", "data") for doc in result.get("source_documents", [])]
                
                # Prepend nearby message if applicable
                if nearby_message:
                    response_text = f"NOTICE: {nearby_message}\n\n{response_text}"
                
                return ChatResponse(
                    response=self._clean_response(response_text),
                    context_used=bool(location_context),
                    detected_location=current_location,
                    suggestions=generate_suggestions(query),
                    sources=list(set(sources))
                )
            except Exception as e:
                logger.error(f"RAG response failed: {e}")
        
        # Try direct LLM response (without RAG) if LLM is available
        if self.llm:
            logger.info(f"Attempting direct LLM response for query: {query}")
            try:
                prompt = f"""You are GuideWell AI, a helpful groundwater assistant. 
Answer the following question about groundwater in {district}.

{f"Current data for {district}:{chr(10)}{location_context}" if location_context else ""}

Question: {query}

IMPORTANT: Use the data provided above to answer. Do NOT say you don't have data if data is provided above.
Provide a helpful, informative response in simple language. Include specific data if available."""
                
                logger.info("Sending prompt to Ollama LLM...")
                # Try different LLM invocation methods
                try:
                    # For LangChain LLMs (Ollama, LlamaCpp)
                    response_text = self.llm.invoke(prompt)
                    logger.info(f"LLM response received: {str(response_text)[:100]}...")
                except Exception as inner_e:
                    logger.warning(f"LLM invoke failed, trying call: {inner_e}")
                    # For direct string output
                    response_text = str(self.llm(prompt))
                
                # Prepend nearby message if applicable
                final_response = self._clean_response(str(response_text))
                if nearby_message:
                    final_response = f"NOTICE: {nearby_message}\n\n{final_response}"
                
                return ChatResponse(
                    response=final_response,
                    context_used=bool(location_context),
                    detected_location=current_location,
                    suggestions=generate_suggestions(query),
                    sources=["llm"]
                )
            except Exception as e:
                logger.error(f"Direct LLM response failed: {e}")
        
        # Fallback to rule-based response
        return await self._fallback_response(query, district, location_context, current_location, nearby_message)
    
    async def _fallback_response(self, query: str, district: str, location_context: str, current_location: str = None, nearby_message: str = None) -> ChatResponse:
        """Generate rule-based fallback response"""
        
        # Prepare nearby area notice if applicable
        nearby_notice = ""
        if nearby_message:
            nearby_notice = f"NOTICE: {nearby_message}\n\n"
        
        # Try to find matching knowledge
        knowledge_response = find_best_knowledge_match(query)
        
        if knowledge_response:
            # Append location context if available
            response = knowledge_response.strip()
            if location_context and district:
                response += f"\n\nGroundwater Situation in {district}:\n{location_context}"
            
            # Add nearby notice at the beginning if applicable
            if nearby_notice:
                response = nearby_notice + response
            
            return ChatResponse(
                response=response,
                context_used=bool(location_context),
                detected_location=current_location,
                suggestions=generate_suggestions(query),
                sources=["knowledge_base"]
            )
        
        # Check if asking about water level in a specific location
        query_lower = query.lower()
        is_water_level_query = any(kw in query_lower for kw in ["water level", "waterlevel", "level in", "depth in"])
        
        if is_water_level_query and location_context:
            water_level_response = f"""{nearby_notice}Groundwater Status in {district}:
{location_context}

TIPS:
- Water levels below 10 mbgl are generally considered safe
- Levels above 15 mbgl indicate stress on groundwater resources
- Regular monitoring helps track seasonal changes"""
            
            return ChatResponse(
                response=water_level_response.strip(),
                context_used=True,
                detected_location=current_location,
                suggestions=generate_suggestions(query),
                sources=["groundwater_data"]
            )
        
        # Generic response for unmatched queries
        fallback_text = "I don't have specific data for this location yet."
        if location_context:
            fallback_text = location_context

        generic_response = f"""{nearby_notice}I understand you're asking about {query}.

Let me share what I know about groundwater in {district}:
{fallback_text}

Common topics I can help with:
- Is groundwater safe in your area?
- Can you dig a borewell?
- Why water levels are reducing
- How to improve groundwater
- Understanding water quality

Please try rephrasing your question, or ask about specific topics above!"""
        
        return ChatResponse(
            response=generic_response.strip(),
            context_used=bool(location_context),
            detected_location=current_location,
            suggestions=generate_suggestions(query),
            sources=["general"]
        )


# Singleton instance
_chat_service: Optional[ChatService] = None


def get_chat_service() -> ChatService:
    """Get or create chat service instance"""
    global _chat_service
    if _chat_service is None:
        _chat_service = ChatService()
    return _chat_service
