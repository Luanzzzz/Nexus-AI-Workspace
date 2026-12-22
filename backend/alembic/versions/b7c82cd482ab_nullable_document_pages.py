"""Use NULL for unknown or inapplicable page counts."""

import sqlalchemy as sa

from alembic import op

revision = "b7c82cd482ab"
down_revision = "4a712afe1234"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.alter_column(
        "documents",
        "qtd_paginas",
        existing_type=sa.Integer(),
        nullable=True,
        server_default=None,
    )
    op.execute(
        "UPDATE documents SET qtd_paginas = NULL WHERE qtd_paginas = 0 OR (mime_type = 'text/plain' AND qtd_paginas = 1)"
    )


def downgrade() -> None:
    op.execute("UPDATE documents SET qtd_paginas = 0 WHERE qtd_paginas IS NULL")
    op.alter_column(
        "documents",
        "qtd_paginas",
        existing_type=sa.Integer(),
        nullable=False,
        server_default="0",
    )
