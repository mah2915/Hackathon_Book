"""Simple synchronous indexer script."""
import sys
from pathlib import Path
from uuid import uuid4

project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "backend"))

from dotenv import load_dotenv
load_dotenv(project_root / "backend" / ".env")

import psycopg2
from backend.src.config.settings import settings
from rag.indexer.chunker import chunker
from rag.embeddings.generator import embedding_generator
from rag.client import qdrant_client

def main():
    print("=" * 50)
    print("Chapter Indexer")
    print("=" * 50)

    # Connect to database directly
    print("\n1. Connecting to database...")
    conn = psycopg2.connect(settings.database_url)
    cur = conn.cursor()

    print("2. Fetching chapters...")
    cur.execute("""
        SELECT id, title, slug, content_beginner, content_intermediate, content_expert
        FROM chapters ORDER BY "order"
    """)
    chapters = cur.fetchall()
    print(f"   Found {len(chapters)} chapters")

    cur.close()
    conn.close()

    print("\n3. Processing chapters...")
    all_ids = []
    all_embeddings = []
    all_payloads = []

    for ch in chapters:
        ch_id, title, slug, beg, inter, exp = ch
        print(f"   - {title}")

        for level, content in [("beginner", beg), ("intermediate", inter), ("expert", exp)]:
            if not content:
                continue

            # Chunk the content
            chunks = chunker.chunk_text(content, str(ch_id), title, slug, level)

            for chunk in chunks:
                # Generate embedding
                embedding = embedding_generator.generate(chunk.text)

                all_ids.append(str(uuid4()))
                all_embeddings.append(embedding)
                all_payloads.append({
                    "chapter_id": chunk.chapter_id,
                    "chapter_title": chunk.chapter_title,
                    "chapter_slug": chunk.chapter_slug,
                    "chunk_index": chunk.chunk_index,
                    "text": chunk.text,
                    "token_count": chunk.token_count,
                    "expertise_level": chunk.expertise_level,
                    "start_index": chunk.start_index,
                    "end_index": chunk.end_index,
                })

    print(f"\n   Total chunks created: {len(all_ids)}")

    print("\n4. Uploading to Qdrant...")
    batch_size = 50
    for i in range(0, len(all_ids), batch_size):
        end = min(i + batch_size, len(all_ids))
        qdrant_client.upsert_vectors(
            "textbook_chunks",
            all_ids[i:end],
            all_embeddings[i:end],
            all_payloads[i:end]
        )
        print(f"   Uploaded {end}/{len(all_ids)}")

    print("\n5. Verifying...")
    info = qdrant_client.get_collection_info("textbook_chunks")
    print(f"   Collection status: {info}")

    print("\n" + "=" * 50)
    print("Indexing complete!")
    print("=" * 50)

if __name__ == "__main__":
    main()
