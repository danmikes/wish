"""

add email
Revision ID: 06f83d42177a
Revises: 6f6876048b95
Create Date: 2026-12-06 10:20:33.170387

"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '06f83d42177a'
down_revision = '6f6876048b95'
branch_labels = None
depends_on = None


def upgrade():
  with op.batch_alter_table('user', schema=None) as batch_op:
    batch_op.add_column(sa.Column('email', sa.String(length=120), nullable=True))
    batch_op.create_unique_constraint('uq_user_email', ['email'])
    batch_op.alter_column(
      'password_hash',
      existing_type=sa.String(length=128),
      type_=sa.String(length=256),
      existing_nullable=False,
    )


def downgrade():
  with op.batch_alter_table('user', schema=None) as batch_op:
    batch_op.alter_column(
      'password_hash',
      existing_type=sa.String(length=256),
      type_=sa.String(length=128),
      existing_nullable=False,
    )
    batch_op.drop_constraint('uq_user_email', type_='unique')
    batch_op.drop_column('email')
