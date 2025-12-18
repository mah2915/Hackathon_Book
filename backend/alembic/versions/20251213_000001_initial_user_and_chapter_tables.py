"""Initial User and Chapter tables

Revision ID: 20251213_000001
Revises:
Create Date: 2025-12-13

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '20251213_000001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create expertise_level enum type
    expertise_level_enum = postgresql.ENUM(
        'beginner', 'intermediate', 'expert',
        name='expertiselevel',
        create_type=True
    )
    expertise_level_enum.create(op.get_bind(), checkfirst=True)

    # Create users table
    op.create_table(
        'users',
        sa.Column('id', postgresql.UUID(as_uuid=False), nullable=False),
        sa.Column('email', sa.String(255), nullable=False),
        sa.Column('password_hash', sa.String(255), nullable=False),
        sa.Column('name', sa.String(100), nullable=True),
        sa.Column(
            'expertise_level',
            postgresql.ENUM('beginner', 'intermediate', 'expert', name='expertiselevel', create_type=False),
            nullable=False,
            server_default='beginner'
        ),
        sa.Column('programming_experience', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('email_verified', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('email')
    )
    op.create_index('idx_user_email', 'users', ['email'], unique=True)

    # Create chapters table
    op.create_table(
        'chapters',
        sa.Column('id', postgresql.UUID(as_uuid=False), nullable=False),
        sa.Column('order', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(200), nullable=False),
        sa.Column('slug', sa.String(100), nullable=False),
        sa.Column('content_beginner', sa.Text(), nullable=False),
        sa.Column('content_intermediate', sa.Text(), nullable=False),
        sa.Column('content_expert', sa.Text(), nullable=False),
        sa.Column('summary', sa.Text(), nullable=True),
        sa.Column('estimated_read_time', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('order'),
        sa.UniqueConstraint('slug')
    )
    op.create_index('idx_chapter_order', 'chapters', ['order'], unique=True)
    op.create_index('idx_chapter_slug', 'chapters', ['slug'], unique=True)


def downgrade() -> None:
    # Drop chapters table
    op.drop_index('idx_chapter_slug', table_name='chapters')
    op.drop_index('idx_chapter_order', table_name='chapters')
    op.drop_table('chapters')

    # Drop users table
    op.drop_index('idx_user_email', table_name='users')
    op.drop_table('users')

    # Drop expertise_level enum type
    expertise_level_enum = postgresql.ENUM(
        'beginner', 'intermediate', 'expert',
        name='expertiselevel'
    )
    expertise_level_enum.drop(op.get_bind(), checkfirst=True)
