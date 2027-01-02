import typing

import quizcomp.parser.document
import quizcomp.testing.base

class TestDocument(quizcomp.testing.base.BaseTest):
    """ Test parsed documents. """

    def test_to_md_style_round_trip(self) -> None:
        """ Parsing the Markdown output should preserve the style of the original document. """

        test_cases: typing.List[str] = [
            '<style>{"font-size": 12}</style>\n\nText',
            'Root\n\n:::block\n\n<style>{"font-size": null}</style>\n\nChild\n\n:::\n\nAfter',
            '::::block\n\n<style>{"text-align": "center"}</style>\n\nOuter\n\n:::block\n\n<style>{"font-size": 10}</style>\n\nInner\n\n:::\n\n::::',
        ]

        for text in test_cases:
            with self.subTest(msg = text):
                document = quizcomp.parser.document.ParsedDocument.parse_text(text)
                original_ast = document.get_ast().to_pod()

                output = document.to_md()
                reparsed = quizcomp.parser.document.ParsedDocument.parse_text(output)

                self.assertJSONDictEqual(original_ast, reparsed.get_ast().to_pod())
                self.assertEqual(output, reparsed.to_md())

                # Rendering should not change the original document.
                self.assertEqual(text, document.text)
                self.assertJSONDictEqual(original_ast, document.get_ast().to_pod())
