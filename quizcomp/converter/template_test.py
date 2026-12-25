import copy
import os
import typing

import edq.util.dirent

import quizcomp.converter.convert
import quizcomp.data.templates
import quizcomp.model.constants
import quizcomp.testing.base

BUILTIN_TEMPLATES_DIR: str = os.path.abspath(os.path.dirname(os.path.realpath(quizcomp.data.templates.__file__)))
QUIZ_PATH: str = os.path.join(quizcomp.testing.base.GOOD_QUIZZES_DIR, 'all-basic-questions', quizcomp.model.constants.QUIZ_FILENAME)

class TemplateConverterTest(quizcomp.testing.base.BaseTest):
    """ Test template converters with a custom template dir. """

    def test_custom_template_dir(self) -> None:
        """ Test that templates are loaded from a custom template dir (when one is provided). """

        # [(name, format, builtin template dir to start from, files to write over it, expected output, error substring), ...]
        test_cases: typing.List[typing.Tuple[str, quizcomp.model.constants.Format, typing.Union[str, None], typing.Dict[str, str],
                str, typing.Union[str, None]]] = [
            (
                'Markdown - Custom Quiz Template',
                quizcomp.model.constants.Format.MD,
                'edq-md',
                {'quiz.template': 'Custom Quiz: {{ this.name }}'},
                'Custom Quiz: All Basic Questions',
                None,
            ),
            (
                'TeX - Custom Quiz Template',
                quizcomp.model.constants.Format.TEX,
                'edq-tex',
                {'quiz.template': 'Custom Quiz: << this.name >>'},
                'Custom Quiz: All Basic Questions',
                None,
            ),
            (
                'HTML - Custom CSS',
                quizcomp.model.constants.Format.HTML,
                'edq-html',
                {
                    'quiz.template': '<style>{{ css_content }}</style>',
                    'quiz.css': '.custom-css-marker { color: red; }',
                },
                '<style>\n .custom-css-marker { color: red; }\n</style>',
                None,
            ),
            (
                'Error - Missing Dir',
                quizcomp.model.constants.Format.MD,
                None,
                {},
                '',
                'does not exist or is not a dir',
            ),
        ]

        for (i, test_case) in enumerate(test_cases):
            (case_name, format, builtin_dir, files, expected, error_substring) = test_case

            with self.subTest(msg = f"Case {i} ({case_name}):"):
                template_dir = os.path.join(edq.util.dirent.get_temp_dir(prefix = 'quizcomp-test-template-'), 'template')
                if (builtin_dir is not None):
                    edq.util.dirent.copy(os.path.join(BUILTIN_TEMPLATES_DIR, builtin_dir), template_dir)

                for (filename, content) in files.items():
                    edq.util.dirent.write_file(os.path.join(template_dir, filename), content)

                quiz = copy.deepcopy(self.load_quiz(QUIZ_PATH))
                variant = quiz.create_variant()

                try:
                    actual = quizcomp.converter.convert.convert_variant(
                        variant,
                        format = format,
                        constructor_args = {'template_dir': template_dir},
                    )
                except Exception as ex:
                    error_string = self.format_error_string(ex)
                    if (error_substring is None):
                        self.fail(f"Unexpected error: '{error_string}'.")

                    self.assertIn(error_substring, error_string, 'Error is not as expected.')

                    continue

                if (error_substring is not None):
                    self.fail(f"Did not get expected error: '{error_substring}'.")

                self.assertEqual(expected, actual)
