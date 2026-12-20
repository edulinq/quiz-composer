import os

import edq.util.dirent
import edq.util.time

import quizcomp.testing.base
import quizcomp.util.pdf

QUIZ_PATH: str = os.path.join(quizcomp.testing.base.GOOD_QUIZZES_DIR, 'simple', 'quiz.json')

class PDFTest(quizcomp.testing.base.BaseTest):
    """ Test PDF utilities. """

    def test_make_with_path_overrides(self) -> None:
        """ Test that overrides are applied before variants are made. """

        temp_dir = edq.util.dirent.get_temp_dir('edq-test-pdf-overrides-')

        (quiz, _, _) = quizcomp.util.pdf.make_with_path(
            QUIZ_PATH,
            overrides = ['quiz.date=2026-07-17', 'quiz.practice=false'],
            base_out_dir = temp_dir,
            skip_key = True,
            skip_tex = True,
            skip_pdf = True,
        )

        self.assertEqual(edq.util.time.Timestamp.guess('2026-07-17'), quiz.date)
        self.assertFalse(quiz.practice)
