"""
Service Verification Script
Verifies that all external services (database, Qdrant, etc.) are accessible.
"""

import asyncio
import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent
sys.path.insert(0, str(backend_path))


async def verify_database() -> tuple[bool, str]:
    """Verify database connection."""
    try:
        from src.config.database import async_session_maker
        from sqlalchemy import text

        async with async_session_maker() as session:
            result = await session.execute(text("SELECT 1"))
            result.scalar()
        return True, "Connected successfully"
    except Exception as e:
        return False, str(e)


async def verify_qdrant() -> tuple[bool, str]:
    """Verify Qdrant connection."""
    try:
        from qdrant_client import QdrantClient
        from src.config.settings import settings

        client = QdrantClient(
            url=settings.qdrant_url,
            api_key=settings.qdrant_api_key,
        )

        # Try to list collections
        collections = client.get_collections()
        return True, f"Connected, {len(collections.collections)} collections"
    except Exception as e:
        return False, str(e)


async def verify_llm() -> tuple[bool, str]:
    """Verify LLM API access."""
    try:
        from src.config.settings import settings

        if not settings.openai_api_key:
            return False, "OPENAI_API_KEY not configured"

        import httpx

        base_url = settings.openai_base_url or "https://api.openai.com/v1"
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{base_url}/models",
                headers={"Authorization": f"Bearer {settings.openai_api_key}"},
                timeout=10.0,
            )
            if response.status_code == 200:
                return True, "API accessible"
            else:
                return False, f"API returned {response.status_code}"
    except Exception as e:
        return False, str(e)


async def verify_translation() -> tuple[bool, str]:
    """Verify translation service."""
    try:
        from src.config.settings import settings

        if settings.google_translate_api_key:
            return True, "Google Translate API key configured"

        # Try fallback googletrans
        try:
            from googletrans import Translator
            translator = Translator()
            result = translator.translate("hello", dest="es")
            if result.text:
                return True, "Using googletrans fallback"
        except Exception:
            pass

        return False, "No translation service configured"
    except Exception as e:
        return False, str(e)


async def verify_all():
    """Run all verifications."""
    print("=" * 60)
    print("Service Verification")
    print("=" * 60)
    print()

    services = [
        ("Database (PostgreSQL)", verify_database),
        ("Vector DB (Qdrant)", verify_qdrant),
        ("LLM API (OpenAI)", verify_llm),
        ("Translation Service", verify_translation),
    ]

    results = []
    all_passed = True

    for name, verify_fn in services:
        print(f"Checking {name}...", end=" ", flush=True)
        success, message = await verify_fn()
        results.append((name, success, message))

        if success:
            print(f"✓ {message}")
        else:
            print(f"✗ {message}")
            all_passed = False

    print()
    print("=" * 60)

    if all_passed:
        print("All services verified successfully!")
        return 0
    else:
        print("Some services failed verification.")
        print("Check your .env configuration and service availability.")
        return 1


async def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(description="Verify external service connections")
    parser.add_argument(
        "--service",
        choices=["database", "qdrant", "llm", "translation"],
        help="Verify a specific service only",
    )
    args = parser.parse_args()

    if args.service:
        service_map = {
            "database": ("Database", verify_database),
            "qdrant": ("Qdrant", verify_qdrant),
            "llm": ("LLM", verify_llm),
            "translation": ("Translation", verify_translation),
        }
        name, fn = service_map[args.service]
        success, message = await fn()
        print(f"{name}: {'✓' if success else '✗'} {message}")
        sys.exit(0 if success else 1)
    else:
        result = await verify_all()
        sys.exit(result)


if __name__ == "__main__":
    asyncio.run(main())
