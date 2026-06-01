"""initial schema

Revision ID: 001
Revises:
Create Date: 2024-01-01 00:00:00.000000
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("email", sa.Text(), unique=True, nullable=False),
        sa.Column("password_hash", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.text("NOW()")),
    )
    op.create_index("ix_users_email", "users", ["email"])

    op.create_table(
        "projects",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("genre", sa.Text()),
        sa.Column("subgenre", sa.Text()),
        sa.Column("mood", postgresql.JSONB()),
        sa.Column("bpm", sa.Float()),
        sa.Column("musical_key", sa.Text()),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.text("NOW()")),
        sa.Column("updated_at", sa.DateTime(), nullable=False, server_default=sa.text("NOW()")),
    )
    op.create_index("ix_projects_user_id", "projects", ["user_id"])

    op.create_table(
        "audio_files",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("project_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("projects.id"), nullable=False),
        sa.Column("storage_url", sa.Text(), nullable=False),
        sa.Column("original_filename", sa.Text()),
        sa.Column("duration_seconds", sa.Float()),
        sa.Column("mime_type", sa.Text()),
        sa.Column("analysis_status", sa.Text(), server_default="pending"),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.text("NOW()")),
    )
    op.create_index("ix_audio_files_project_id", "audio_files", ["project_id"])

    op.create_table(
        "audio_analysis",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("audio_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("audio_files.id"), nullable=False, unique=True),
        sa.Column("bpm", sa.Float()),
        sa.Column("estimated_key", sa.Text()),
        sa.Column("beat_timestamps", postgresql.JSONB()),
        sa.Column("downbeat_estimates", postgresql.JSONB()),
        sa.Column("energy_curve", postgresql.JSONB()),
        sa.Column("suggested_sections", postgresql.JSONB()),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.text("NOW()")),
    )
    op.create_index("ix_audio_analysis_audio_id", "audio_analysis", ["audio_id"])

    op.create_table(
        "lyric_sections",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("project_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("projects.id"), nullable=False),
        sa.Column("section_type", sa.Text(), nullable=False),
        sa.Column("title", sa.Text()),
        sa.Column("position", sa.Integer(), server_default="0"),
        sa.Column("lyrics", postgresql.JSONB(), nullable=False),
        sa.Column("ai_generated", sa.Boolean(), server_default="false"),
        sa.Column("notes", postgresql.JSONB()),
        sa.Column("performance_suggestions", postgresql.JSONB()),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.text("NOW()")),
        sa.Column("updated_at", sa.DateTime(), nullable=False, server_default=sa.text("NOW()")),
    )
    op.create_index("ix_lyric_sections_project_id", "lyric_sections", ["project_id"])

    op.create_table(
        "lyric_analysis",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("lyric_section_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("lyric_sections.id"), nullable=False),
        sa.Column("syllable_counts", postgresql.JSONB()),
        sa.Column("rhyme_groups", postgresql.JSONB()),
        sa.Column("rhyme_density", sa.Float()),
        sa.Column("readability_score", sa.Float()),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.text("NOW()")),
    )
    op.create_index("ix_lyric_analysis_section_id", "lyric_analysis", ["lyric_section_id"])

    op.create_table(
        "flowfit_results",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("project_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("projects.id"), nullable=False),
        sa.Column("lyric_section_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("lyric_sections.id"), nullable=False),
        sa.Column("overall_score", sa.Float(), nullable=False),
        sa.Column("bar_scores", postgresql.JSONB(), nullable=False),
        sa.Column("global_feedback", postgresql.JSONB(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.text("NOW()")),
    )
    op.create_index("ix_flowfit_results_project_id", "flowfit_results", ["project_id"])
    op.create_index("ix_flowfit_results_section_id", "flowfit_results", ["lyric_section_id"])


def downgrade():
    op.drop_table("flowfit_results")
    op.drop_table("lyric_analysis")
    op.drop_table("lyric_sections")
    op.drop_table("audio_analysis")
    op.drop_table("audio_files")
    op.drop_table("projects")
    op.drop_table("users")
