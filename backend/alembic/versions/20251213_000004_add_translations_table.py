"""Add translations table

Revision ID: 20251213_000004
Revises: 20251213_000003
Create Date: 2025-12-13

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '20251213_000004'
down_revision: Union[str, None] = '20251213_000003'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'translations',
        sa.Column('id', postgresql.UUID(as_uuid=False), nullable=False),
        sa.Column('chapter_id', postgresql.UUID(as_uuid=False), nullable=False),
        sa.Column('language', sa.String(10), nullable=False),
        sa.Column('expertise_level', sa.String(20), nullable=False),
        sa.Column('content_hash', sa.String(64), nullable=False),
        sa.Column('translated_content', sa.Text(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['chapter_id'], ['chapters.id'], ondelete='CASCADE'),
    )
    op.create_index('ix_translations_language', 'translations', ['language'])
    op.create_index(
        'ix_translation_chapter_lang_level',
        'translations',
        ['chapter_id', 'language', 'expertise_level'],
        unique=True
    )


def downgrade() -> None:
    op.drop_index('ix_translation_chapter_lang_level', table_name='translations')
    op.drop_index('ix_translations_language', table_name='translations')
    op.drop_table('translations')
