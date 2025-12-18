"""
Index chapters into Qdrant vector database.
Run this script to populate the chatbot's knowledge base.
"""
import sys
from pathlib import Path
from uuid import uuid4

# Setup paths FIRST before any imports
project_root = Path(__file__).parent.resolve()
backend_path = project_root / "backend"
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(backend_path))

# Load env
from dotenv import load_dotenv
load_dotenv(backend_path / ".env")

# Now import everything
print("Loading dependencies...")
import psycopg2
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from src.config.settings import settings

print("Initializing models...")
# Initialize embedding model
model = SentenceTransformer('all-MiniLM-L6-v2')

# Initialize Qdrant client
qdrant = QdrantClient(
    url=settings.qdrant_url,
    api_key=settings.qdrant_api_key,
    timeout=60
)

def chunk_text(text, chunk_size=350, overlap=50):
    """Simple chunker - splits text into overlapping chunks."""
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunk = ' '.join(words[start:end])
        chunks.append(chunk)
        start = end - overlap
        if start >= len(words) - overlap:
            break
    return chunks

def main():
    print("=" * 50)
    print("Indexing chapters into Qdrant")
    print("=" * 50)

    # Connect to database
    print("\n1. Connecting to database...")
    conn = psycopg2.connect(settings.database_url)
    cur = conn.cursor()

    # Fetch chapters
    print("2. Fetching chapters...")
    cur.execute("""
        SELECT id, title, slug, content_beginner, content_intermediate, content_expert
        FROM chapters ORDER BY "order"
    """)
    chapters = cur.fetchall()
    print(f"   Found {len(chapters)} chapters")

    cur.close()
    conn.close()

    # Process each chapter
    print("\n3. Processing chapters...")
    all_points = []

    for ch_id, title, slug, beg, inter, exp in chapters:
        print(f"   - {title}")

        for level, content in [("beginner", beg), ("intermediate", inter), ("expert", exp)]:
            if not content:
                continue

            # Chunk the content
            chunks = chunk_text(content)

            for idx, chunk_text_content in enumerate(chunks):
                # Generate embedding
                embedding = model.encode(chunk_text_content).tolist()

                all_points.append({
                    "id": str(uuid4()),
                    "vector": embedding,
                    "payload": {
                        "chapter_id": str(ch_id),
                        "chapter_title": title,
                        "chapter_slug": slug,
                        "chunk_index": idx,
                        "text": chunk_text_content,
                        "token_count": len(chunk_text_content.split()),
                        "expertise_level": level,
                        "start_index": 0,
                        "end_index": len(chunk_text_content),
                    }
                })

    print(f"   Total chunks: {len(all_points)}")

    # Upload to Qdrant
    print("\n4. Uploading to Qdrant...")
    from qdrant_client.http import models

    batch_size = 50
    for i in range(0, len(all_points), batch_size):
        batch = all_points[i:i+batch_size]
        points = [
            models.PointStruct(
                id=p["id"],
                vector=p["vector"],
                payload=p["payload"]
            )
            for p in batch
        ]
        qdrant.upsert(collection_name="textbook_chunks", points=points)
        print(f"   Uploaded {min(i+batch_size, len(all_points))}/{len(all_points)}")

    # Verify
    print("\n5. Verifying...")
    info = qdrant.get_collection("textbook_chunks")
    print(f"   Points in collection: {info.points_count}")

    print("\n" + "=" * 50)
    print("DONE! Chatbot should now work.")
    print("=" * 50)

if __name__ == "__main__":
    main()
