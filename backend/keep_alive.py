"""
Keep-Alive Service for Render Backend
Pings the backend every 14 minutes to prevent spin-down
"""

import asyncio
import aiohttp
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Configuration
PING_INTERVAL_MINUTES = 14
BACKEND_URLS = [
    # Add your Render backend URL here
    # "https://your-render-backend.onrender.com/api/health",
]

async def ping_url(session: aiohttp.ClientSession, url: str) -> bool:
    """Ping a single URL and return success status"""
    try:
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=30)) as response:
            if response.status == 200:
                logger.info(f"✅ Ping successful: {url} - Status: {response.status}")
                return True
            else:
                logger.warning(f"⚠️ Ping returned non-200: {url} - Status: {response.status}")
                return False
    except asyncio.TimeoutError:
        logger.error(f"❌ Ping timeout: {url}")
        return False
    except Exception as e:
        logger.error(f"❌ Ping failed: {url} - Error: {str(e)}")
        return False

async def keep_alive_loop():
    """Main keep-alive loop"""
    logger.info("🚀 Keep-Alive Service Started")
    logger.info(f"📊 Ping interval: {PING_INTERVAL_MINUTES} minutes")
    logger.info(f"🎯 Targets: {len(BACKEND_URLS)} URLs")
    
    async with aiohttp.ClientSession() as session:
        while True:
            logger.info(f"⏰ Starting ping cycle at {datetime.now().isoformat()}")
            
            # Ping all URLs
            tasks = [ping_url(session, url) for url in BACKEND_URLS]
            results = await asyncio.gather(*tasks)
            
            # Summary
            success_count = sum(results)
            logger.info(f"📈 Ping cycle complete: {success_count}/{len(BACKEND_URLS)} successful")
            
            # Wait for next cycle
            wait_seconds = PING_INTERVAL_MINUTES * 60
            logger.info(f"😴 Sleeping for {PING_INTERVAL_MINUTES} minutes...")
            await asyncio.sleep(wait_seconds)

def main():
    """Entry point"""
    if not BACKEND_URLS:
        logger.error("❌ No backend URLs configured! Add your Render URL to BACKEND_URLS list.")
        logger.info("Example: 'https://your-app.onrender.com/api/health'")
        return
    
    try:
        asyncio.run(keep_alive_loop())
    except KeyboardInterrupt:
        logger.info("👋 Keep-Alive Service stopped by user")

if __name__ == "__main__":
    main()
