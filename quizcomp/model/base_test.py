import os
import typing

import edq.testing.unittest
import edq.util.serial
import edq.util.time

import quizcomp.model.base
import quizcomp.model.config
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
                'String - Unquoted',
                ['quiz.term_name=Fall 2026'],
                {'quiz': {'term_name': 'Fall 2026'}},
                None,
            ),

            (
                'JSON - Bool and Int',
                ['quiz.practice=false', 'group.pick_count=2'],
                {'quiz': {'practice': False}, 'group': {'pick_count': 2}},
                None,
            ),

            (
                'JSON - Dict',
                ['quiz.attributes={"term_codes": [1, 2]}'],
                {'quiz': {'attributes': {'term_codes': [1, 2]}}},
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
                'does not start with',
            ),

            (
                'Error - Empty Field',
                ['quiz.=value'],
                {},
                'does not start with',
            ),

            (
                'Error - Skipped Field',
                ['quiz.base_dir=/tmp'],
                {},
                'cannot set skipped field',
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

    def test_deserialize_with_overrides(self) -> None:
        """ Test applying quiz, group, and question overrides during deserialization. """

        quiz_path = os.path.join(quizcomp.testing.base.GOOD_QUIZZES_DIR, 'simple', 'quiz.json')
        overrides = quizcomp.model.base.CoreType.parse_overrides([
            'quiz.name=Override Quiz',
            'quiz.date=2026-07-17',
            'group.name=Override Group',
            'question.custom_header=Custom Header',
        ])
        context = edq.util.serial.SerializationContext(extra = {quizcomp.model.base.OVERRIDES_CONTEXT_KEY: overrides})

        quiz = quizcomp.model.quiz.Quiz.from_path(quiz_path, context = context)
        group = quiz.get_groups()[0]  # pylint: disable=no-member
        question = group.get_questions()[0]

        self.assertEqual('Override Quiz', quiz.name)  # pylint: disable=no-member
        self.assertEqual(edq.util.time.Timestamp.guess('2026-07-17'), quiz.date)  # pylint: disable=no-member
        self.assertEqual('Override Group', group.name)
        self.assertEqual('Custom Header', question.get_config(quizcomp.model.config.OPTION_CUSTOM_HEADER))
