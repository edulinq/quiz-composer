import typing

import quizcomp.converter.convert
import quizcomp.model.constants
import quizcomp.model.group
import quizcomp.model.question
import quizcomp.model.quiz
import quizcomp.testing.base

class ConstantsTest(quizcomp.testing.base.BaseTest):
    """ Test generating labels for choices. """

    def test_default_choice_base_labels_length(self) -> None:
        """ Test the number of base labels, which the other tests use as a literal. """

        self.assertEqual(26, len(quizcomp.model.constants.DEFAULT_CHOICE_BASE_LABELS))

    def test_get_choice_label_base(self) -> None:
        """ Test getting the label for a single choice. """

        # [(name, index, max choices, base labels, expected label, error substring), ...]
        test_cases: typing.List[typing.Tuple[str, int, int, typing.Union[typing.List[str], None], str, typing.Union[str, None]]] = [
            ('Single Choice', 0, 1, None, 'A', None),
            ('Few Choices - First', 0, 5, None, 'A', None),
            ('Few Choices - Last', 4, 5, None, 'E', None),
            ('Single Letters - Last', 25, 26, None, 'Z', None),

            ('Two Letters - First', 0, 27, None, 'AA', None),
            ('Two Letters - Second', 1, 27, None, 'AB', None),
            ('Two Letters - Carry', 26, 27, None, 'BA', None),
            ('Two Letters - Thirty', 29, 30, None, 'BD', None),
            ('Two Letters - Max First', 0, 676, None, 'AA', None),
            ('Two Letters - Max Last', 675, 676, None, 'ZZ', None),

            ('Custom - Single', 1, 3, ['1', '2', '3'], '2', None),
            ('Custom - Reversed', 0, 3, ['Z', 'Y', 'X'], 'Z', None),
            ('Custom - Two Letters', 3, 4, ['Z', 'Y', 'X'], 'YZ', None),

            ('Error - Negative Index', -1, 5, None, '', 'between 0 and 4'),
            ('Error - Index Too Large', 5, 5, None, '', 'between 0 and 4'),
            ('Error - No Choices', 0, 0, None, '', 'between 1 and 676'),
            ('Error - Too Many Choices', 0, 677, None, '', 'between 1 and 676'),
        ]

        for (i, test_case) in enumerate(test_cases):
            (case_name, index, max_choices, base_labels, expected, error_substring) = test_case

            with self.subTest(msg = f"Case {i} ({case_name}):"):
                try:
                    actual = quizcomp.model.constants.get_choice_label(index, max_choices, base_labels)
                except Exception as ex:
                    error_string = self.format_error_string(ex)
                    if (error_substring is None):
                        self.fail(f"Unexpected error: '{error_string}'.")

                    self.assertIn(error_substring, error_string, 'Error is not as expected.')

                    continue

                if (error_substring is not None):
                    self.fail(f"Did not get expected error: '{error_substring}'.")

                self.assertEqual(expected, actual)

    def test_choice_label_render_double(self) -> None:
        """ Test the labels of a multiple choice question with more choices than base labels. """

        question = quizcomp.model.question.Question.from_pod({
            'prompt': 'Many Choices',
            'question_type': 'multiple_choice',
            'answers': [{'correct': (i == 0), 'text': f"choice_{i}"} for i in range(30)],
        })

        content = _to_markdown(question)

        self.assertIn('AA. choice_0', content)
        self.assertIn('AB. choice_1', content)
        self.assertIn('BA. choice_26', content)
        self.assertIn('BD. choice_29', content)
        self.assertNotIn('\nZ. choice', content)

    def test_choice_label_render_single(self) -> None:
        """ Test that a multiple choice question with only base labels still uses single letters. """

        question = quizcomp.model.question.Question.from_pod({
            'prompt': 'Few Choices',
            'question_type': 'multiple_choice',
            'answers': [{'correct': (i == 0), 'text': f"choice_{i}"} for i in range(26)],
        })

        content = _to_markdown(question)

        self.assertIn('A. choice_0', content)
        self.assertIn('Z. choice_25', content)
        self.assertNotIn('AA. choice', content)

    def test_matching_label_render_double(self) -> None:
        """ Test the labels of a matching question with more matches than base labels. """

        question = quizcomp.model.question.Question.from_pod({
            'prompt': 'Many Matches',
            'question_type': 'matching',
            'answers': {
                'matches': [[f"left_{i}", f"right_{i}"] for i in range(30)],
            },
        })

        content = _to_markdown(question, answer_key = True)

        self.assertIn('AA. right_0', content)
        self.assertIn('BD. right_29', content)

        # The key shows the label of the matching right for each left.
        self.assertIn('left_0: *AA. right_0*', content)
        self.assertIn('left_29: *BD. right_29*', content)

    def test_group_name_label_render_double(self) -> None:
        """ Test the default question names in a group with more questions than base labels. """

        questions = [quizcomp.model.question.Question.from_pod({
            'prompt': f"Question {i}",
            'question_type': 'multiple_choice',
            'answers': [{'correct': True, 'text': 'a'}, {'correct': False, 'text': 'b'}],
        }) for i in range(30)]

        group = quizcomp.model.group.Group(children = typing.cast(typing.Any, questions), **quizcomp.model.quiz.DUMMY_GROUP_DATA.copy())
        group_name = group.get_name()

        self.assertEqual(f"{group_name} - Question AA", questions[0].get_name())
        self.assertEqual(f"{group_name} - Question BD", questions[-1].get_name())

    def test_choice_label_render_custom(self) -> None:
        """ Test that custom labels are used for multiple choice questions, including two-character labels. """

        question = quizcomp.model.question.Question.from_pod({
            'prompt': 'Custom Labels',
            'question_type': 'multiple_choice',
            'answers': [{'correct': (i == 0), 'text': f"choice_{i}"} for i in range(4)],
            'choice_labels': ['Z', 'Y', 'X'],
        })

        content = _to_markdown(question)

        self.assertIn('ZZ. choice_0', content)
        self.assertIn('ZY. choice_1', content)
        self.assertIn('YZ. choice_3', content)

    def test_matching_label_render_custom(self) -> None:
        """ Test that custom labels are used for matching questions. """

        question = quizcomp.model.question.Question.from_pod({
            'prompt': 'Custom Labels',
            'question_type': 'matching',
            'answers': {'matches': [['left_0', 'right_0'], ['left_1', 'right_1']]},
            'choice_labels': ['1', '2', '3'],
        })

        content = _to_markdown(question, answer_key = True)

        self.assertIn('1. right_0', content)
        self.assertIn('left_1: *2. right_1*', content)

def _to_markdown(question: quizcomp.model.question.Question, answer_key: bool = False) -> str:
    """ Convert a question to markdown. """

    return quizcomp.converter.convert.convert_question(
        question,
        format = quizcomp.model.constants.Format.MD,
        constructor_args = {'answer_key': answer_key},
    )
