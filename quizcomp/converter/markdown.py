import typing

import quizcomp.converter.template
import quizcomp.model.constants

class MarkdownTemplateConverter(quizcomp.converter.template.TemplateConverter):
    """
    A converter to convert a quiz to Markdown using templates.
    """

    def __init__(self, **kwargs: typing.Any) -> None:
        super().__init__(quizcomp.model.constants.Format.MD, 'edq-md', **kwargs)
