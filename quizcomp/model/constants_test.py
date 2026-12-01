import typing

import edq.testing.unittest

import quizcomp.model.constants

class TestChoiceLabels(edq.testing.unittest.BaseTest):
    """ Test generating labels for choices. """

    def test_get_choice_label(self) -> None:
        """ Test getting the label for a single choice. """

        # [(name, index, max choices, expected label, error substring), ...]
        test_cases: typing.List[typing.Tuple[str, int, int, str, typing.Union[str, None]]] = [
            ('Single Choice', 0, 1, 'A', None),
            ('Few Choices - First', 0, 5, 'A', None),
            ('Few Choices - Last', 4, 5, 'E', None),
            ('Single Letters - Last', 25, 26, 'Z', None),

            ('Two Letters - First', 0, 27, 'AA', None),
            ('Two Letters - Second', 1, 27, 'AB', None),
            ('Two Letters - Carry', 26, 27, 'BA', None),
            ('Two Letters - Thirty', 29, 30, 'BD', None),
            ('Two Letters - Max First', 0, 676, 'AA', None),
            ('Two Letters - Max Last', 675, 676, 'ZZ', None),

            ('Error - Negative Index', -1, 5, '', 'between 0 and 4'),
            ('Error - Index Too Large', 5, 5, '', 'between 0 and 4'),
            ('Error - No Choices', 0, 0, '', 'between 1 and 676'),
            ('Error - Too Many Choices', 0, 677, '', 'between 1 and 676'),
        ]

        for (i, test_case) in enumerate(test_cases):
            (case_name, index, max_choices, expected, error_substring) = test_case

            with self.subTest(msg = f"Case {i} ({case_name}):"):
                try:
                    actual = quizcomp.model.constants.get_choice_label(index, max_choices)
                except Exception as ex:
                    error_string = self.format_error_string(ex)
                    if (error_substring is None):
                        self.fail(f"Unexpected error: '{error_string}'.")

                    self.assertIn(error_substring, error_string, 'Error is not as expected.')

                    continue

                if (error_substring is not None):
                    self.fail(f"Did not get expected error: '{error_substring}'.")

                self.assertEqual(expected, actual)

    def test_get_choice_label_default_max(self) -> None:
        """ Test that the default number of choices uses single letters. """

        self.assertEqual('A', quizcomp.model.constants.get_choice_label(0))
        self.assertEqual('Z', quizcomp.model.constants.get_choice_label(25))

    def test_get_choice_label_same_length_and_unique(self) -> None:
        """ Test that all labels for a set of choices have the same length and are unique. """

        for max_choices in [1, 2, 26, 27, 100, 676]:
            with self.subTest(msg = f"Max choices: {max_choices}"):
                labels = [quizcomp.model.constants.get_choice_label(i, max_choices) for i in range(max_choices)]

                self.assertEqual(1, len(set(len(label) for label in labels)))
                self.assertEqual(max_choices, len(set(labels)))
