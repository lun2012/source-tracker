"""Initial migration

Revision ID: 001_initial
Revises:
Create Date: 2024-01-01 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = '001_initial'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create source_type enum
    source_type_enum = postgresql.ENUM('rss', 'website', 'blog', 'person', name='sourcetype')
    source_type_enum.create(op.get_bind())

    # Create sources table
    op.create_table(
        'sources',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('url', sa.String(2048), nullable=False),
        sa.Column('source_type', sa.Enum('rss', 'website', 'blog', 'person', name='sourcetype'), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('is_active', sa.Boolean(), default=True),
        sa.Column('check_interval_hours', sa.Integer(), default=24),
        sa.Column('last_checked_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('last_error', sa.Text(), nullable=True),
        sa.Column('config', postgresql.JSONB(), default={}),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    # Create updates table
    op.create_table(
        'updates',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('source_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('sources.id', ondelete='CASCADE'), nullable=False),
        sa.Column('title', sa.String(500), nullable=False),
        sa.Column('url', sa.String(2048), nullable=False),
        sa.Column('content_hash', sa.String(64), nullable=False),
        sa.Column('summary', sa.Text(), nullable=True),
        sa.Column('published_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('fetched_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('is_read', sa.Boolean(), default=False),
        sa.Column('metadata', postgresql.JSONB(), default={}),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    # Create indexes
    op.create_index('idx_sources_active', 'sources', ['is_active'], postgresql_where=sa.text('is_active = true'))
    op.create_index('idx_sources_last_checked', 'sources', ['last_checked_at'])
    op.create_index('idx_updates_source_id', 'updates', ['source_id'])
    op.create_index('idx_updates_fetched_at', 'updates', ['fetched_at'])
    op.create_index('idx_updates_is_read', 'updates', ['is_read'], postgresql_where=sa.text('is_read = false'))
    op.create_index('idx_updates_content_hash', 'updates', ['source_id', 'content_hash'], unique=True)


def downgrade() -> None:
    op.drop_table('updates')
    op.drop_table('sources')
    op.execute('DROP TYPE sourcetype')
