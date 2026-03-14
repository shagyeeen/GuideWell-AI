"""
GuideWell AI - Configuration Settings
Centralized configuration management using Pydantic Settings
"""

import os
from functools import lru_cache
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # App Info
    app_name: str = "GuideWell AI"
    app_version: str = "1.0.0"
    app_description: str = "Guiding communities with groundwater intelligence"
    debug: bool = True
    
    # Server Configuration
    host: str = "0.0.0.0"
    port: int = 8000
    
    # CORS Settings
    cors_origins: list = ["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173"]
    
    # Data Paths
    data_dir: str = "./data"
    groundwater_csv: str = "data/groundwater_data.csv"
    
    # Vector Database
    chroma_persist_dir: str = "./vectordb"
    embedding_model: str = "all-MiniLM-L6-v2"
    
    # LLM Configuration
    # Option 1: Google Gemini
    gemini_api_key: Optional[str] = None
    gemini_model: str = "gemini-pro"
    
    # Option 2: Ollama (local)
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "mistral"
    
    # Option 3: LlamaCpp (local GGUF models)
    llamacpp_model_path: Optional[str] = None
    llamacpp_n_ctx: int = 2048
    llamacpp_n_gpu_layers: int = 0  # Set to -1 to use all GPU layers if you have GPU
    
    # Option 4: Use simple rule-based fallback
    use_fallback_llm: bool = False  # If True, use rule-based when no LLM available
    
    # RAG Settings
    retrieval_k: int = 3
    max_tokens: int = 512
    temperature: float = 0.7
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()


# Create settings instance
settings = get_settings()
