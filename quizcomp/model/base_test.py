import os
import typing

import edq.testing.unittest
import edq.util.time

import quizcomp.model.base
import quizcomp.model.question
import quizcomp.model.quiz
import quizcomp.testing.base

class TestCoreType(edq.testing.unittest.BaseTest):
    """ Test basic operations of the core type. """

    def test_get_hierarchical_value(self) -> None:
        """ Test getting hierarchical values. """

        # [(case name, grandparent init kwargs, parent init kwargs, child init kwargs, value type, key, expected, error substring), ...]
        test_cases: typing.List[typing.Tuple[
                str,
                typing.Dict[str, typing.Any],
                typing.Dict[str, typing.Any],
                typing.Dict[str, typing.Any],
                str,
                str,
                typing.Any,
                typing.Union[str, None]
        ]] = [
            (
                'Missing - Empty',
                {},
                {},
                {},
                'attributes',
                'key',
                None,
                None,
            ),

            (
                'Self - Base',
                {},
                {},
                {'attributes': {'key': 'a'}},
                'attributes',
                'key',
                'a',
                None,
            ),

            (
                'Parent - Base',
                {},
                {'attributes': {'key': 'a'}},
                {},
                'attributes',
                'key',
                'a',
                None,
            ),

            (
                'GParent - Base',
                {'attributes': {'key': 'a'}},
                {},
                {},
                'attributes',
                'key',
                'a',
                None,
            ),

            (
                'Child - Override Ancestors',
                {'attributes': {'key': 'z'}},
                {'attributes': {'key': 'b'}},
                {'attributes': {'key': 'a'}},
                'attributes',
                'key',
                'a',
                None,
            ),

            (
                'Parent - Override GParent',
                {'attributes': {'key': 'z'}},
                {'attributes': {'key': 'a'}},
                {},
                'attributes',
                'key',
                'a',
                None,
            ),

            (
                'First - Parent Base',
                {},
                {'attributes_first': {'key': 'a'}},
                {},
                'attributes',
                'key',
                'a',
                None,
            ),

            (
                'Last - Parent Base',
                {},
                {'attributes_last': {'key': 'a'}},
                {},
                'attributes',
                'key',
                'a',
                None,
            ),

            (
                'First - GParent Base',
                {'attributes_first': {'key': 'a'}},
                {},
                {},
                'attributes',
                'key',
                'a',
                None,
            ),

            (
                'Last - GParent Base',
                {'attributes_last': {'key': 'a'}},
                {},
                {},
                'attributes',
                'key',
                'a',
                None,
            ),

            (
                'First - Override Base',
                {},
                {'attributes': {'key': 'z'}, 'attributes_first': {'key': 'a'}},
                {},
                'attributes',
                'key',
                'a',
                None,
            ),

            (
                'Last - Override Base',
                {},
                {'attributes': {'key': 'z'}, 'attributes_last': {'key': 'a'}},
                {},
                'attributes',
                'key',
                'a',
                None,
            ),

            (
                'Last - Override First',
                {},
                {'attributes_first': {'key': 'z'}, 'attributes_last': {'key': 'a'}},
                {},
                'attributes',
                'key',
                'a',
                None,
            ),

            (
                'Error - Unknown Value Type',
                {},
                {},
                {},
                'zzz',
                'key',
                None,
                'Unknown value type',
            ),
        ]

        for (i, test_case) in enumerate(test_cases):
            (case_name, gparent_kwargs, parent_kwargs, child_kwargs, value_type, key, expected, error_substring) = test_case

            with self.subTest(msg = f"Case {i} ({case_name}):"):
                gparent = quizcomp.model.base.CoreType(**gparent_kwargs)
                parent = quizcomp.model.base.CoreType(**parent_kwargs)
                child = quizcomp.model.base.CoreType(**child_kwargs)

                parent.children.append(child)
                child.parent = parent

                gparent.children.append(parent)
                parent.parent = gparent

                try:
                    actual = child._get_hierarchical_value(value_type, key)
                except Exception as ex:
                    error_string = self.format_error_string(ex)
                    if (error_substring is None):
                        self.fail(f"Unexpected error: '{error_string}'.")

                    self.assertIn(error_substring, error_string, 'Error is not as expected.')

                    continue

                if (error_substring is not None):
                    self.fail(f"Did not get expected error: '{error_substring}'.")

                self.assertEqual(expected, actual)

    def test_parse_overrides_base(self) -> None:
        """ Test parsing override strings into core type override dicts. """

        # [(case name, raw overrides, expected, error substring), ...]
        test_cases: typing.List[typing.Tuple[
                str,
                typing.Union[typing.List[str], None],
                typing.Dict[str, typing.Dict[str, typing.Any]],
                typing.Union[str, None],
        ]] = [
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
                'Scalar - String',
                ['quiz.term_name=Fall 2026'],
                {'quiz': {'term_name': 'Fall 2026'}},
                None,
            ),

            (
                'Scalar - Bool Int and Float',
                ['quiz.practice=false', 'group.pick_count=2', 'question.points=1.5'],
                {'quiz': {'practice': False}, 'group': {'pick_count': 2}, 'question': {'points': 1.5}},
                None,
            ),

            (
                'Scalar - Non-Finite Float Kept As String',
                ['quiz.date=Infinity'],
                {'quiz': {'date': 'Infinity'}},
                None,
            ),

            (
                'Scalar - Leading Zeros And Underscores Kept As String',
                ['quiz.lms_id=00123', 'quiz.term_name=2026_01'],
                {'quiz': {'lms_id': '00123', 'term_name': '2026_01'}},
                None,
            ),

            (
                'Nested - Multiple Keys',
                ['quiz.hints.width=0.5', 'quiz.hints.inline=true'],
                {'quiz': {'hints': {'width': 0.5, 'inline': True}}},
                None,
            ),

            (
                'Target - Case Insensitive',
                ['Question.custom_header=Header'],
                {'question': {'custom_header': 'Header'}},
                None,
            ),

            (
                'Repeated - Last Wins',
                ['quiz.term_name=A', 'quiz.term_name=B'],
                {'quiz': {'term_name': 'B'}},
                None,
            ),

            (
                'Error - Missing Separator',
                ['quiz.date'],
                {},
                'is not in the form',
            ),

            (
                'Error - Missing Target Prefix',
                ['practice=false'],
                {},
                'must specify',
            ),

            (
                'Error - Empty Field Part',
                ['quiz..name=value'],
                {},
                'must specify',
            ),

            (
                'Error - Unknown Target Type',
                ['variant.name=A'],
                {},
                'unknown target type',
            ),

            (
                'Error - Skipped Field',
                ['quiz.base_dir=/tmp'],
                {},
                'cannot set disallowed field',
            ),

            (
                'Error - Structural Collection Field',
                ['quiz.groups=bad'],
                {},
                'cannot set disallowed field',
            ),

            (
                'Error - Scalar To Nested Conflict',
                ['quiz.hints=flat', 'quiz.hints.inline=true'],
                {},
                'conflicts with non-nested field',
            ),

            (
                'Error - Nested To Scalar Conflict',
                ['quiz.hints.inline=true', 'quiz.hints=flat'],
                {},
                'conflicts with nested field',
            ),
        ]

        for (i, test_case) in enumerate(test_cases):
            (case_name, raw_overrides, expected, error_substring) = test_case

            with self.subTest(msg = f"Case {i} ({case_name}):"):
                try:
                    actual = quizcomp.model.base.CoreType.parse_overrides(raw_overrides)
                except Exception as ex:
                    error_string = self.format_error_string(ex)
                    if (error_substring is None):
                        self.fail(f"Unexpected error: '{error_string}'.")

                    self.assertIn(error_substring, error_string, 'Error is not as expected.')

                    continue

                if (error_substring is not None):
                    self.fail(f"Did not get expected error: '{error_substring}'.")

                self.assertEqual(expected, actual)

    def test_from_path_with_overrides_base(self) -> None:
        """ Test loading core types via from_path_with_overrides(). """

        quiz_path = os.path.join(quizcomp.testing.base.GOOD_QUIZZES_DIR, 'all-basic-questions', 'quiz.json')
        question_path = os.path.join(quizcomp.testing.base.GOOD_QUESTIONS_DIR, 'options-hints-inline', 'question.json')

        # [(case name, target class, path, overrides, expected top-level attrs, error substring), ...]
        test_cases: typing.List[typing.Tuple[
                str,
                typing.Type[quizcomp.model.base.CoreType],
                str,
                typing.Union[typing.Dict[str, typing.Dict[str, typing.Any]], typing.List[str], None],
                typing.Dict[str, typing.Any],
                typing.Union[str, None],
        ]] = [
            (
                'Empty - None',
                quizcomp.model.quiz.Quiz,
                quiz_path,
                None,
                {'name': 'All Basic Questions'},
                None,
            ),

            (
                'Empty - Dict',
                quizcomp.model.quiz.Quiz,
                quiz_path,
                {},
                {'name': 'All Basic Questions'},
                None,
            ),

            (
                'Pre-Parsed Dict - Case Insensitive Target',
                quizcomp.model.quiz.Quiz,
                quiz_path,
                {'Quiz': {'name': 'Dict Override Quiz'}},
                {'name': 'Dict Override Quiz'},
                None,
            ),

            (
                'Quiz - Nested Attributes Override Top-Level Alias',
                quizcomp.model.quiz.Quiz,
                quiz_path,
                [
                    'quiz.name=Override Quiz',
                    'quiz.date=2026-07-17',
                    'quiz.hints.inline=true',
                    'quiz.attributes.shuffle_answers=true',
                ],
                {
                    'name': 'Override Quiz',
                    'date': edq.util.time.Timestamp.guess('2026-07-17'),
                    'hints': {'inline': True},
                    'attributes': {'shuffle_answers': True},
                },
                None,
            ),

            (
                'Question - Nested Hints Merge Preserves Sibling Keys',
                quizcomp.model.question.Question,
                question_path,
                ['question.hints.width=0.5'],
                {'hints': {'inline': True, 'width': 0.5}},
                None,
            ),

            (
                'Error - Dict With Unknown Target Type',
                quizcomp.model.quiz.Quiz,
                quiz_path,
                {'variant': {'name': 'A'}},
                {},
                'unknown target type',
            ),

            (
                'Error - Nested Override On Non-Dict JSON Field',
                quizcomp.model.quiz.Quiz,
                quiz_path,
                ['quiz.name.sub=bad'],
                {},
                'Cannot apply nested override to non-dict field',
            ),
        ]

        for (i, test_case) in enumerate(test_cases):
            (case_name, target_cls, path, overrides, expected, error_substring) = test_case

            with self.subTest(msg = f"Case {i} ({case_name}):"):
                try:
                    actual = target_cls.from_path_with_overrides(path, overrides = overrides)
                except Exception as ex:
                    error_string = self.format_error_string(ex)
                    if (error_substring is None):
                        self.fail(f"Unexpected error: '{error_string}'.")

                    self.assertIn(error_substring, error_string, 'Error is not as expected.')

                    continue

                if (error_substring is not None):
                    self.fail(f"Did not get expected error: '{error_substring}'.")

                for (field_name, expected_value) in expected.items():
                    self.assertEqual(expected_value, getattr(actual, field_name), f"Field '{field_name}'.")

    def test_from_path_with_overrides_children(self) -> None:
        """ Test that group and question overrides apply directly to every child group and question. """

        quiz_path = os.path.join(quizcomp.testing.base.GOOD_QUIZZES_DIR, 'all-basic-questions', 'quiz.json')
        quiz = quizcomp.model.quiz.Quiz.from_path_with_overrides(quiz_path, overrides = [
            'group.points=5',
            'question.points=2',
            'question.custom_header=Custom Header',
        ])

        groups = quiz.get_groups()
        self.assertGreater(len(groups), 1)

        for group in groups:
            self.assertEqual(5, group.points)
            self.assertNotIn('custom_header', group.attributes)

            for question in group.get_questions():
                self.assertEqual(2, question.points)
                self.assertEqual('Custom Header', question.attributes.get('custom_header', None))
