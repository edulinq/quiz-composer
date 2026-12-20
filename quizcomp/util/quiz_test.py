import inspect
import os
import typing

import edq.util.time

import quizcomp.model.base
import quizcomp.model.quiz
import quizcomp.testing.base
import quizcomp.util.quiz

QUIZ_PATH: str = os.path.join(quizcomp.testing.base.GOOD_QUIZZES_DIR, 'simple', 'quiz.json')

class QuizUtilTest(quizcomp.testing.base.BaseTest):
    """ Test quiz utilities. """

    def test_apply_overrides_base(self) -> None:
        """ Test applying overrides to a quiz. """

        # [(name, overrides, expected attributes, error substring), ...]
        test_cases: typing.List[typing.Tuple[str, typing.Union[typing.List[str], None], typing.Dict[str, typing.Any], typing.Union[str, None]]] = [
            (
                'Empty - None',
                None,
                {},
                None,
            ),

            (
                'Empty - List',
                [],
                {},
                None,
            ),

            (
                'String - Unquoted',
                ['quiz.term_name=Fall 2026'],
                {'term_name': 'Fall 2026'},
                None,
            ),

            (
                'Bool and Int - JSON',
                ['quiz.practice=false', 'quiz.allowed_attempts=3'],
                {'practice': False, 'allowed_attempts': 3},
                None,
            ),

            (
                'Date - Day',
                ['quiz.date=2026-07-17'],
                {'date': edq.util.time.Timestamp.guess('2026-07-17')},
                None,
            ),

            (
                'Enum - Value',
                ['quiz.hide_results=always'],
                {'hide_results': quizcomp.model.quiz.HideResultsBehavior.ALWASY_HIDE},
                None,
            ),

            (
                'Dict - JSON',
                ['quiz.attributes={"term_codes": [1, 2]}'],
                {'attributes': {'term_codes': [1, 2]}},
                None,
            ),

            (
                'Repeated - Last Wins',
                ['quiz.term_name=A', 'quiz.term_name=B'],
                {'term_name': 'B'},
                None,
            ),

            (
                'Error - Missing Separator',
                ['quiz.date'],
                {},
                'is not in the form',
            ),

            (
                'Error - Missing Prefix',
                ['practice=false'],
                {},
                'does not start with',
            ),

            (
                'Error - Unknown Field',
                ['quiz.not_a_field=value'],
                {},
                'unknown quiz field',
            ),

            (
                'Error - Unmodifiable Field',
                ['quiz.children=[]'],
                {},
                'unknown quiz field',
            ),

            (
                'Error - Wrong Type Bool',
                ['quiz.practice=maybe'],
                {},
                'wrong type',
            ),

            (
                'Error - Wrong Type Int From Bool',
                ['quiz.allowed_attempts=true'],
                {},
                'wrong type',
            ),

            (
                'Error - Wrong Type Dict',
                ['quiz.attributes=true'],
                {},
                'wrong type',
            ),

            (
                'Error - Invalid Enum Value',
                ['quiz.hide_results=invalid'],
                {},
                'Failed to deserialize',
            ),

            (
                'Error - Invalid Date',
                ['quiz.date=Infinity'],
                {},
                'Failed to deserialize',
            ),
        ]

        for (i, test_case) in enumerate(test_cases):
            (case_name, overrides, expected, error_substring) = test_case

            with self.subTest(msg = f"Case {i} ({case_name}):"):
                quiz = self.load_quiz(QUIZ_PATH)

                try:
                    actual = quizcomp.util.quiz.apply_overrides(quiz, overrides)
                except Exception as ex:
                    error_string = self.format_error_string(ex)
                    if (error_substring is None):
                        self.fail(f"Unexpected error: '{error_string}'.")

                    self.assertIn(error_substring, error_string, 'Error is not as expected.')

                    continue

                if (error_substring is not None):
                    self.fail(f"Did not get expected error: '{error_substring}'.")

                for (name, expected_value) in expected.items():
                    self.assertEqual(expected_value, getattr(actual, name), f"Attribute '{name}'.")

    def test_override_fields_are_quiz_fields(self) -> None:
        """ Test that every overridable field is a real field of a quiz (so the table cannot drift from the model). """

        quiz_fields = set(inspect.signature(quizcomp.model.quiz.Quiz.__init__).parameters)
        base_fields = set(inspect.signature(quizcomp.model.base.CoreType.__init__).parameters)

        self.assertEqual(set(), set(quizcomp.util.quiz.OVERRIDE_FIELDS) - quiz_fields - base_fields)

    def test_apply_overrides_no_mutation(self) -> None:
        """ Test that applying overrides does not modify the original quiz. """

        quiz = self.load_quiz(QUIZ_PATH)
        original_term_name = quiz.term_name

        actual = quizcomp.util.quiz.apply_overrides(quiz, ['quiz.term_name=Override Term'])

        self.assertEqual(original_term_name, quiz.term_name)
        self.assertEqual('Override Term', actual.term_name)
