"""Price type : decimal -> integer

Revision ID: 6f6876048b95
Revises: c3f54bf7a5c6
Create Date: 2026-12-05 19:05:11.814331

"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '6f6876048b95'
down_revision = 'c3f54bf7a5c6'
branch_labels = None
depends_on = None


def upgrade():
  op.execute('UPDATE wish SET price = ROUND(price) WHERE price IS NOT NULL')
  with op.batch_alter_table('wish') as batch:
    batch.alter_column(
      'price',
      existing_type=sa.Numeric(10, 2),
      type_=sa.Integer(),
      existing_nullable=True,
    )


def downgrade():
  with op.batch_alter_table('wish') as batch:
    batch.alter_column(
      'price',
      existing_type=sa.Integer(),
      type_=sa.Numeric(10, 2),
      existing_nullable=True,
    )
