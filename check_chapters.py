"""Quick script to check if chapters exist in database."""
import asyncio
import sys
from pathlib import Path

# Add paths
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "backend"))

# Load environment variables
from dotenv import load_dotenv
load_dotenv(project_root / "backend" / ".env")

async def check_chapters():
    from backend.src.config.database import get_db_context
    from sqlalchemy import select, text

    async with get_db_context() as db:
        # Check if chapters table exists and count rows
        result = await db.execute(text("SELECT COUNT(*) FROM chapters"))
        count = result.scalar()
        print(f"Chapters in database: {count}")

        if count > 0:
            # Get chapter titles
            result = await db.execute(text("SELECT \"order\", title FROM chapters ORDER BY \"order\""))
            rows = result.fetchall()
            for order, title in rows:
                print(f"  Chapter {order}: {title}")

if __name__ == "__main__":
    asyncio.run(check_chapters())
