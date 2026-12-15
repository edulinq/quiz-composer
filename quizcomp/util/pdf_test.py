import os
import tempfile

import edq.util.time

import quizcomp.testing.base
import quizcomp.util.pdf


QUIZ_PATH: str = os.path.join(
    quizcomp.testing.base.GOOD_QUIZZES_DIR,
    'simple',
    'quiz.json',
)

class PDFTest(quizcomp.testing.base.BaseTest):
    """ Tests for PDF creation utilities. """

    def test_make_with_path_applies_overrides(self) -> None:
        """ PDF creation should use quiz overrides before making variants. """

        with tempfile.TemporaryDirectory() as out_dir:
            (quiz, _, _) = quizcomp.util.pdf.make_with_path(
                QUIZ_PATH,
                overrides = ['quiz.date=2026-07-17', 'quiz.practice=false'],
                base_out_dir = out_dir,
                skip_key = True,
                skip_tex = True,
                skip_pdf = True,
            )

        self.assertEqual(quiz.date, edq.util.time.Timestamp.guess('2026-07-17'))
        self.assertFalse(quiz.practice)
