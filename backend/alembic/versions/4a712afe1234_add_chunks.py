"""Add document chunks and page count."""

import sqlalchemy as sa

from alembic import op

revision = "4a712afe1234"
down_revision = "845eb9180446"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "documents",
        sa.Column("qtd_paginas", sa.Integer(), nullable=False, server_default="0"),
    )
    op.create_check_constraint(
        "ck_documents_qtd_paginas", "documents", "qtd_paginas >= 0"
    )
    op.create_unique_constraint(
        "uq_documents_id_workspace_id", "documents", ["id", "workspace_id"]
    )
    op.create_table(
        "chunks",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("document_id", sa.Integer(), nullable=False),
        sa.Column("workspace_id", sa.Integer(), nullable=False),
        sa.Column("conteudo", sa.Text(), nullable=False),
        sa.Column("chunk_index", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["document_id", "workspace_id"],
            ["documents.id", "documents.workspace_id"],
            name="fk_chunks_document_workspace",
            ondelete="CASCADE",
        ),
        sa.UniqueConstraint(
            "document_id", "chunk_index", name="uq_chunks_document_index"
        ),
    )


def downgrade() -> None:
    op.drop_table("chunks")
    op.drop_constraint("uq_documents_id_workspace_id", "documents", type_="unique")
    op.drop_constraint("ck_documents_qtd_paginas", "documents", type_="check")
    op.drop_column("documents", "qtd_paginas")
