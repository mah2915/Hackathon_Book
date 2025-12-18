"""Run the chapter indexer with proper imports."""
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

# Now import and run the indexer
from rag.indexer.index_chapters import index_all_chapters

async def main():
    print("Starting chapter indexing...")
    result = await index_all_chapters(recreate=True)
    print(f"\nResult: {result}")
    return result["success"]

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
