import typing

import edq.testing.unittest

import quizcomp.model.base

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

    def test_get_choice_label_base(self) -> None:
        """ Test getting a choice label using configured (and inherited) labels. """

        # [(case name, parent init kwargs, child init kwargs, expected, error substring), ...]
        test_cases: typing.List[typing.Tuple[
                str,
                typing.Dict[str, typing.Any],
                typing.Dict[str, typing.Any],
                str,
                typing.Union[str, None]
        ]] = [
            ('Default', {}, {}, 'B', None),
            ('Self', {}, {'attributes': {'choice_labels': ['1', '2', '3']}}, '2', None),
            ('Inherited', {'attributes': {'choice_labels': ['1', '2', '3']}}, {}, '2', None),
            ('Override', {'attributes': {'choice_labels': ['1', '2', '3']}}, {'attributes': {'choice_labels': ['z', 'y', 'x']}}, 'y', None),

            ('Error - Not A List', {}, {'attributes': {'choice_labels': 'ZYX'}}, '', 'must be a list of strings'),
            ('Error - Not Strings', {}, {'attributes': {'choice_labels': [1, 2, 3]}}, '', 'must be a list of strings'),
            ('Error - Too Few Labels', {}, {'attributes': {'choice_labels': []}}, '', 'between 1 and 0'),
        ]

        for (i, test_case) in enumerate(test_cases):
            (case_name, parent_kwargs, child_kwargs, expected, error_substring) = test_case

            with self.subTest(msg = f"Case {i} ({case_name}):"):
                try:
                    child = quizcomp.model.base.CoreType(**child_kwargs)
                    quizcomp.model.base.CoreType(children = [child], **parent_kwargs)
                    actual = child.get_choice_label(1, 3)
                except Exception as ex:
                    error_string = self.format_error_string(ex)
                    if (error_substring is None):
                        self.fail(f"Unexpected error: '{error_string}'.")

                    self.assertIn(error_substring, error_string, 'Error is not as expected.')

                    continue

                if (error_substring is not None):
                    self.fail(f"Did not get expected error: '{error_substring}'.")

                self.assertEqual(expected, actual)

    def test_get_effective_style_base(self) -> None:
        """ Test computing the effective style. """

        # [(case name, grandparent init kwargs, parent init kwargs, child init kwargs, child index, expected), ...]
        # Three children are always created, and the child at the chosen index will get the child init kwargs.
        test_cases: typing.List[typing.Tuple[
                str,
                typing.Dict[str, typing.Any],
                typing.Dict[str, typing.Any],
                typing.Dict[str, typing.Any],
                int,
                typing.Dict[str, typing.Any],
        ]] = [
            (
                'Empty',
                {},
                {},
                {},
                0,
                {},
            ),
            (
                'Self',
                {},
                {},
                {'style': {'font-size': 10}},
                0,
                {'font-size': 10},
            ),
            (
                'Inherit From Parent',
                {},
                {'style': {'font-size': 12, 'text-align': 'left'}},
                {'style': {'font-size': 10}},
                0,
                {'font-size': 10, 'text-align': 'left'},
            ),
            (
                'Inherit From Grandparent',
                {'style': {'font-size': 14, 'content-align': 'center'}},
                {},
                {},
                0,
                {'font-size': 14, 'content-align': 'center'},
            ),
            (
                'Grandparent Overridden By Parent',
                {'style': {'font-size': 14, 'content-align': 'center'}},
                {'style': {'font-size': 12}},
                {},
                0,
                {'font-size': 12, 'content-align': 'center'},
            ),
            (
                'Grandparent Overridden By Parent And Self',
                {'style': {'font-size': 14, 'content-align': 'center', 'text-align': 'left'}},
                {'style': {'font-size': 12, 'text-align': 'right'}},
                {'style': {'font-size': 10}},
                0,
                {'font-size': 10, 'content-align': 'center', 'text-align': 'right'},
            ),
            (
                'Parent First Modifier',
                {},
                {'style': {'font-size': 12}, 'style_first': {'font-size': 16}},
                {},
                0,
                {'font-size': 16},
            ),
            (
                'Parent First Modifier - Not First',
                {},
                {'style': {'font-size': 12}, 'style_first': {'font-size': 16}},
                {},
                1,
                {'font-size': 12},
            ),
            (
                'Parent Last Modifier',
                {},
                {'style': {'font-size': 12}, 'style_last': {'font-size': 18}},
                {},
                2,
                {'font-size': 18},
            ),
            (
                'Parent Last Modifier - Not Last',
                {},
                {'style': {'font-size': 12}, 'style_last': {'font-size': 18}},
                {},
                1,
                {'font-size': 12},
            ),
        ]

        for (name, gparent_kwargs, parent_kwargs, child_kwargs, child_index, expected) in test_cases:
            with self.subTest(msg = name):
                children = [quizcomp.model.base.CoreType(name = f'child-{i}') for i in range(3)]
                children[child_index] = quizcomp.model.base.CoreType(**child_kwargs)
                child = children[child_index]

                parent = quizcomp.model.base.CoreType(children = children, **parent_kwargs)
                quizcomp.model.base.CoreType(children = [parent], **gparent_kwargs)

                self.assertJSONDictEqual(expected, child.get_effective_style())
