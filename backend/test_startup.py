import sys
from pathlib import Path
import logging

# Add backend to sys.path
sys.path.append(str(Path.cwd()))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("test_startup")

try:
    logger.info("Importing services...")
    from app.services.groundwater_service import get_groundwater_service
    from app.services.chat_service import get_chat_service
    
    logger.info("Initializing groundwater service...")
    gw = get_groundwater_service()
    logger.info(f"Districts: {len(gw.get_districts())}")
    
    logger.info("Initializing chat service...")
    chat = get_chat_service()
    logger.info("Startup test successful!")
except Exception as e:
    logger.error(f"Startup test failed: {e}", exc_info=True)
    sys.exit(1)
