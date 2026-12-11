"""Initial StudyPoint schema

Revision ID: 0001
Revises:
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = '0001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('email', sa.String(length=320), nullable=False),
        sa.Column('password_hash', sa.Text(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.CheckConstraint("email <> '' AND email = lower(btrim(email))", name=op.f('ck_users_normalized_email')),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_users')),
        sa.UniqueConstraint('email', name=op.f('uq_users_email'))
    )
    op.create_table(
        'courses',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=120), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.CheckConstraint("btrim(name) <> ''", name=op.f('ck_courses_nonempty_name')),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], name=op.f('fk_courses_user_id_users'), ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_courses'))
    )
    op.create_index(op.f('ix_courses_user_id'), 'courses', ['user_id'], unique=False)
    op.create_table(
        'lectures',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('course_id', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('original_filename', sa.String(length=255), nullable=False),
        sa.Column('extracted_text', sa.Text(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.CheckConstraint("btrim(extracted_text) <> ''", name=op.f('ck_lectures_nonempty_text')),
        sa.CheckConstraint("btrim(original_filename) <> ''", name=op.f('ck_lectures_nonempty_filename')),
        sa.CheckConstraint("btrim(title) <> ''", name=op.f('ck_lectures_nonempty_title')),
        sa.ForeignKeyConstraint(['course_id'], ['courses.id'], name=op.f('fk_lectures_course_id_courses'), ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_lectures'))
    )
    op.create_index(op.f('ix_lectures_course_id'), 'lectures', ['course_id'], unique=False)
    op.create_table(
        'flashcards',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('lecture_id', sa.Integer(), nullable=False),
        sa.Column('question', sa.Text(), nullable=False),
        sa.Column('answer', sa.Text(), nullable=False),
        sa.CheckConstraint("btrim(answer) <> ''", name=op.f('ck_flashcards_nonempty_answer')),
        sa.CheckConstraint("btrim(question) <> ''", name=op.f('ck_flashcards_nonempty_question')),
        sa.ForeignKeyConstraint(['lecture_id'], ['lectures.id'], name=op.f('fk_flashcards_lecture_id_lectures'), ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_flashcards'))
    )
    op.create_index(op.f('ix_flashcards_lecture_id'), 'flashcards', ['lecture_id'], unique=False)
    op.create_table(
        'quiz_attempts',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('lecture_id', sa.Integer(), nullable=False),
        sa.Column('score', sa.Integer(), nullable=False),
        sa.Column('total_questions', sa.Integer(), nullable=False),
        sa.Column('submitted_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.CheckConstraint('total_questions > 0 AND score BETWEEN 0 AND total_questions', name=op.f('ck_quiz_attempts_valid_score')),
        sa.ForeignKeyConstraint(['lecture_id'], ['lectures.id'], name=op.f('fk_quiz_attempts_lecture_id_lectures'), ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_quiz_attempts')),
        sa.UniqueConstraint('lecture_id', 'id', name=op.f('uq_quiz_attempts_lecture_id'))
    )
    op.create_table(
        'quiz_questions',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('lecture_id', sa.Integer(), nullable=False),
        sa.Column('question', sa.Text(), nullable=False),
        sa.Column('options', postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column('correct_option_index', sa.Integer(), nullable=False),
        sa.Column('explanation', sa.Text(), nullable=False),
        sa.CheckConstraint("btrim(explanation) <> ''", name=op.f('ck_quiz_questions_nonempty_explanation')),
        sa.CheckConstraint("btrim(question) <> ''", name=op.f('ck_quiz_questions_nonempty_question')),
        sa.CheckConstraint('CASE WHEN jsonb_typeof(options) = \'array\' THEN\n                jsonb_array_length(options) = 4 AND NOT jsonb_path_exists(\n                    options, \'$[*] ? (@.type() != "string" || @ like_regex "^\\\\s*$")\'\n                )\n            ELSE false END', name=op.f('ck_quiz_questions_valid_options')),
        sa.CheckConstraint('correct_option_index BETWEEN 0 AND 3', name=op.f('ck_quiz_questions_valid_correct_option')),
        sa.ForeignKeyConstraint(['lecture_id'], ['lectures.id'], name=op.f('fk_quiz_questions_lecture_id_lectures'), ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_quiz_questions')),
        sa.UniqueConstraint('lecture_id', 'id', name=op.f('uq_quiz_questions_lecture_id'))
    )
    op.create_table(
        'summaries',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('lecture_id', sa.Integer(), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.CheckConstraint("btrim(content) <> ''", name=op.f('ck_summaries_nonempty_content')),
        sa.ForeignKeyConstraint(['lecture_id'], ['lectures.id'], name=op.f('fk_summaries_lecture_id_lectures'), ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_summaries')),
        sa.UniqueConstraint('lecture_id', name=op.f('uq_summaries_lecture_id'))
    )
    op.create_table(
        'attempt_answers',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('lecture_id', sa.Integer(), nullable=False),
        sa.Column('attempt_id', sa.Integer(), nullable=False),
        sa.Column('question_id', sa.Integer(), nullable=False),
        sa.Column('selected_option_index', sa.Integer(), nullable=False),
        sa.Column('is_correct', sa.Boolean(), nullable=False),
        sa.CheckConstraint('selected_option_index BETWEEN 0 AND 3', name=op.f('ck_attempt_answers_valid_selected_option')),
        sa.ForeignKeyConstraint(['lecture_id', 'attempt_id'], ['quiz_attempts.lecture_id', 'quiz_attempts.id'], name=op.f('fk_attempt_answers_lecture_id_quiz_attempts'), ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['lecture_id', 'question_id'], ['quiz_questions.lecture_id', 'quiz_questions.id'], name=op.f('fk_attempt_answers_lecture_id_quiz_questions'), ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_attempt_answers')),
        sa.UniqueConstraint('attempt_id', 'question_id', name=op.f('uq_attempt_answers_attempt_id'))
    )
    op.create_index('ix_attempt_answers_lecture_question', 'attempt_answers', ['lecture_id', 'question_id'], unique=False)
    op.create_table(
        'flashcard_states',
        sa.Column('flashcard_id', sa.Integer(), nullable=False),
        sa.Column('state', sa.String(length=8), server_default='learning', nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.CheckConstraint("state IN ('known', 'learning')", name=op.f('ck_flashcard_states_valid_state')),
        sa.ForeignKeyConstraint(['flashcard_id'], ['flashcards.id'], name=op.f('fk_flashcard_states_flashcard_id_flashcards'), ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('flashcard_id', name=op.f('pk_flashcard_states'))
    )


def downgrade() -> None:
    op.drop_table('flashcard_states')
    op.drop_index('ix_attempt_answers_lecture_question', table_name='attempt_answers')
    op.drop_table('attempt_answers')
    op.drop_table('summaries')
    op.drop_table('quiz_questions')
    op.drop_table('quiz_attempts')
    op.drop_index(op.f('ix_flashcards_lecture_id'), table_name='flashcards')
    op.drop_table('flashcards')
    op.drop_index(op.f('ix_lectures_course_id'), table_name='lectures')
    op.drop_table('lectures')
    op.drop_index(op.f('ix_courses_user_id'), table_name='courses')
    op.drop_table('courses')
    op.drop_table('users')
