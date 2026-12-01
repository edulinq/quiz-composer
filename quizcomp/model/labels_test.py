import typing

import quizcomp.converter.convert
import quizcomp.model.constants
import quizcomp.model.group
import quizcomp.model.question
import quizcomp.model.quiz
import quizcomp.testing.base

LABEL_COUNT: int = 30

class ChoiceLabelUsageTest(quizcomp.testing.base.BaseTest):
    """ Test that large choice labels (e.g., "AA") show up where they are used. """

    def test_choices_markdown(self) -> None:
        """ Test the labels of a multiple choice question with more than 26 choices. """

        question = quizcomp.model.question.Question.from_pod({
            'prompt': 'Many Choices',
            'question_type': 'multiple_choice',
            'answers': [{'correct': (i == 0), 'text': f"choice_{i}"} for i in range(LABEL_COUNT)],
        })

        content = _to_markdown(question)

        self.assertIn('AA. choice_0', content)
        self.assertIn('AB. choice_1', content)
        self.assertIn('BA. choice_26', content)
        self.assertIn('BD. choice_29', content)
        self.assertNotIn('\nZ. choice', content)

    def test_choices_markdown_few(self) -> None:
        """ Test that questions with 26 or fewer choices still use single letters. """

        question = quizcomp.model.question.Question.from_pod({
            'prompt': 'Few Choices',
            'question_type': 'multiple_choice',
            'answers': [{'correct': (i == 0), 'text': f"choice_{i}"} for i in range(26)],
        })

        content = _to_markdown(question)

        self.assertIn('A. choice_0', content)
        self.assertIn('Z. choice_25', content)
        self.assertNotIn('AA. choice', content)

    def test_matching_markdown(self) -> None:
        """ Test the labels of a matching question with more than 26 matches. """

        question = quizcomp.model.question.Question.from_pod({
            'prompt': 'Many Matches',
            'question_type': 'matching',
            'answers': {
                'matches': [[f"left_{i}", f"right_{i}"] for i in range(LABEL_COUNT)],
            },
        })

        content = _to_markdown(question, answer_key = True)

        self.assertIn('AA. right_0', content)
        self.assertIn('BD. right_29', content)

        # The key shows the label of the matching right for each left.
        self.assertIn('left_0: *AA. right_0*', content)
        self.assertIn('left_29: *BD. right_29*', content)

    def test_names_of_children(self) -> None:
        """ Test the default names of children when a parent has more than 26 children. """

        questions = [quizcomp.model.question.Question.from_pod({
            'prompt': f"Question {i}",
            'question_type': 'multiple_choice',
            'answers': [{'correct': True, 'text': 'a'}, {'correct': False, 'text': 'b'}],
        }) for i in range(LABEL_COUNT)]

        group = quizcomp.model.group.Group(children = typing.cast(typing.Any, questions), **quizcomp.model.quiz.DUMMY_GROUP_DATA.copy())
        group_name = group.get_name()

        self.assertEqual(f"{group_name} - Question AA", questions[0].get_name())
        self.assertEqual(f"{group_name} - Question BD", questions[-1].get_name())

def _to_markdown(question: quizcomp.model.question.Question, answer_key: bool = False) -> str:
    """ Convert a question to markdown. """

    return quizcomp.converter.convert.convert_question(
        question,
        format = quizcomp.model.constants.Format.MD,
        constructor_args = {'answer_key': answer_key},
    )
