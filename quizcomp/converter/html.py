import logging
import importlib.resources
import typing

import edq.util.dirent

import quizcomp.converter.template
import quizcomp.data.templates
import quizcomp.model.constants
import quizcomp.model.quiz
import quizcomp.util.html

CSS_FILENAME: str = 'quiz.css'

_logger = logging.getLogger(__name__)

class HTMLTemplateConverter(quizcomp.converter.template.TemplateConverter):
    """
    A converter to convert a quiz to HTML using templates.
    """

    def __init__(self,
            format: quizcomp.model.constants.Format = quizcomp.model.constants.Format.HTML,
            **kwargs: typing.Any) -> None:
        super().__init__(format, 'edq-html', **kwargs)

        pathlib_path = importlib.resources.files(quizcomp.data.templates).joinpath('edq-html').joinpath(CSS_FILENAME)

        if (not pathlib_path.is_file()):
            _logger.warning("Could not find CSS file: '%s'. Continuing without external CSS.", pathlib_path)
            self.env.globals['css_content'] = ''
        else:
            self.env.globals['css_content'] = pathlib_path.read_text(encoding = edq.util.dirent.DEFAULT_ENCODING)

    def finalize(self, quiz: quizcomp.model.quiz.Quiz, text: str) -> str:
        return quizcomp.util.html.clean(text, pretty = True)

class CanvasTemplateConverter(HTMLTemplateConverter):
    """
    A converter to convert a quiz to Canvas-specific HTML using templates.
    """

    def __init__(self, **kwargs: typing.Any) -> None:
        super().__init__(quizcomp.model.constants.Format.CANVAS, **kwargs)
