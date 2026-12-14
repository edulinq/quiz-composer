import os
import tempfile
import typing

import edq.util.time

import quizcomp.model.quiz
import quizcomp.testing.base
import quizcomp.util.pdf


QUIZ_PATH: str = os.path.join(
    quizcomp.testing.base.GOOD_QUIZZES_DIR,
    'simple',
    'quiz.json',
)


class PDFTest(quizcomp.testing.base.BaseTest):
    """ Tests for PDF creation utilities. """

    def _make_with_overrides(self, overrides: typing.List[str]) -> quizcomp.model.quiz.Quiz:
        """ Make a quiz with overrides, skipping external TeX/PDF generation. """

        with tempfile.TemporaryDirectory() as out_dir:
            quiz, _, _ = quizcomp.util.pdf.make_with_path(
                QUIZ_PATH,
                overrides = overrides,
                base_out_dir = out_dir,
                skip_key = True,
                skip_tex = True,
                skip_pdf = True,
            )

        return quiz

    def test_make_with_path_applies_overrides(self) -> None:
        """ Overrides should be parsed and applied before variants are created. """

        quiz = self._make_with_overrides([
            'quiz.date=2026-07-17',
            'quiz.practice=false',
            'quiz.allowed_attempts=3',
            'quiz.term_name=Fall 2026',
            'quiz.attributes={"term_codes": [1, 2]}',
        ])

        self.assertEqual(quiz.date, edq.util.time.Timestamp.guess('2026-07-17'))
        self.assertFalse(quiz.practice)
        self.assertEqual(quiz.allowed_attempts, 3)
        self.assertEqual(quiz.term_name, 'Fall 2026')
        self.assertEqual(quiz.attributes, {'term_codes': [1, 2]})

    def test_make_with_path_rejects_malformed_overrides(self) -> None:
        """ Overrides without key=value syntax should fail clearly. """

        with self.assertRaisesRegex(ValueError, 'KEY=VALUE'):
            self._make_with_overrides(['quiz.date'])

    def test_make_with_path_rejects_unknown_override_fields(self) -> None:
        """ Unknown quiz fields should not be silently accepted. """

        with self.assertRaisesRegex(ValueError, 'Unknown quiz field'):
            self._make_with_overrides(['quiz.not_a_field=value'])

    def test_make_with_path_rejects_invalid_override_values(self) -> None:
        """ Values that do not match a field's type should fail clearly. """

        with self.assertRaisesRegex(ValueError, 'Invalid value for override'):
            self._make_with_overrides(['quiz.practice=maybe'])

        with self.assertRaisesRegex(ValueError, 'Invalid value for override'):
            self._make_with_overrides(['quiz.hide_results=invalid'])

        with self.assertRaisesRegex(ValueError, 'Invalid value for override'):
            self._make_with_overrides(['quiz.date=Infinity'])
