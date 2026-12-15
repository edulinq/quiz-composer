import os
import typing

import edq.util.time

import quizcomp.model.quiz
import quizcomp.testing.base
import quizcomp.util.quiz

QUIZ_PATH: str = os.path.join(
    quizcomp.testing.base.GOOD_QUIZZES_DIR,
    'simple',
    'quiz.json',
)

class QuizTest(quizcomp.testing.base.BaseTest):
    """ Tests for quiz utilities. """

    def _apply_overrides(self, overrides: typing.List[str]) -> quizcomp.model.quiz.Quiz:
        """ Load a quiz and apply the given overrides. """

        quiz = self.load_quiz(QUIZ_PATH)
        return quizcomp.util.quiz.apply_overrides(quiz, overrides)

    def test_apply_overrides(self) -> None:
        """ Overrides should be parsed and applied to the quiz. """

        quiz = self._apply_overrides([
            'quiz.date=2026-07-17',
            'quiz.practice=false',
            'quiz.allowed_attempts=3',
            'quiz.hide_results=always',
            'quiz.term_name=Fall 2026',
            'quiz.attributes={"term_codes": [1, 2]}',
        ])

        self.assertEqual(quiz.date, edq.util.time.Timestamp.guess('2026-07-17'))
        self.assertFalse(quiz.practice)
        self.assertEqual(quiz.allowed_attempts, 3)
        self.assertEqual(quiz.hide_results, quizcomp.model.quiz.HideResultsBehavior.ALWASY_HIDE)
        self.assertEqual(quiz.term_name, 'Fall 2026')
        self.assertEqual(quiz.attributes, {'term_codes': [1, 2]})

    def test_apply_overrides_rejects_malformed_overrides(self) -> None:
        """ Overrides without key=value syntax should fail clearly. """

        with self.assertRaisesRegex(ValueError, 'KEY=VALUE'):
            self._apply_overrides(['quiz.date'])

    def test_apply_overrides_rejects_unknown_fields(self) -> None:
        """ Unknown quiz fields should not be silently accepted. """

        with self.assertRaisesRegex(ValueError, 'Unknown quiz field'):
            self._apply_overrides(['quiz.not_a_field=value'])

    def test_apply_overrides_rejects_invalid_values(self) -> None:
        """ Values that do not match a field's type should fail clearly. """

        with self.assertRaisesRegex(ValueError, 'Invalid value for override'):
            self._apply_overrides(['quiz.practice=maybe'])

        with self.assertRaisesRegex(ValueError, 'Invalid value for override'):
            self._apply_overrides(['quiz.allowed_attempts=true'])

        with self.assertRaisesRegex(ValueError, 'Invalid value for override'):
            self._apply_overrides(['quiz.lms_id=true'])

        with self.assertRaisesRegex(ValueError, 'Invalid value for override'):
            self._apply_overrides(['quiz.attributes=true'])

        with self.assertRaisesRegex(ValueError, 'Invalid value for override'):
            self._apply_overrides(['quiz.hide_results=invalid'])

        with self.assertRaisesRegex(ValueError, 'Invalid value for override'):
            self._apply_overrides(['quiz.date=Infinity'])
