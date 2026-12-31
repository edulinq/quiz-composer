import os
import typing

import quizcomp.converter.convert
import quizcomp.model.constants
import quizcomp.model.quiz
import quizcomp.testing.base

SIMPLE_QUIZ_PATH: str = os.path.join(quizcomp.testing.base.GOOD_QUIZZES_DIR, 'simple', 'quiz.json')

class TestConverterStyle(quizcomp.testing.base.BaseTest):
    """ Test that style on core types is passed along to the renderers. """

    def test_core_style_passed_to_renderer(self) -> None:
        """ Style set on a quiz should show up in the rendered output of its documents. """

        # [(format, expected substring), ...]
        test_cases: typing.List[typing.Tuple[quizcomp.model.constants.Format, str]] = [
            (quizcomp.model.constants.Format.HTML, 'font-size: 14.00pt'),
            (quizcomp.model.constants.Format.TEX, 'fontsize{14.00pt}'),
        ]

        for (format, expected) in test_cases:
            with self.subTest(msg = format.value):
                quiz = typing.cast(quizcomp.model.quiz.Quiz, self.load_quiz(SIMPLE_QUIZ_PATH).copy())
                quiz.style = {'font-size': 14}

                variant = quiz.create_variant()
                output = quizcomp.converter.convert.convert_variant(variant, format = format)

                self.assertIn(expected, output)


    def test_removed_style_not_kept_after_conversion(self) -> None:
        """ Style removed from a variant after conversion should not show up in a later conversion. """

        # [(format, expected substring), ...]
        test_cases: typing.List[typing.Tuple[quizcomp.model.constants.Format, str]] = [
            (quizcomp.model.constants.Format.HTML, 'font-size: 14.00pt'),
            (quizcomp.model.constants.Format.TEX, 'fontsize{14.00pt}'),
        ]

        for (format, expected) in test_cases:
            with self.subTest(msg = format.value):
                quiz = typing.cast(quizcomp.model.quiz.Quiz, self.load_quiz(SIMPLE_QUIZ_PATH).copy())
                quiz.style = {'font-size': 14}

                variant = quiz.create_variant()
                output = quizcomp.converter.convert.convert_variant(variant, format = format)
                self.assertIn(expected, output)

                # Remove the style and convert the same variant again.
                variant.style = {}

                output = quizcomp.converter.convert.convert_variant(variant, format = format)
                self.assertNotIn(expected, output)
