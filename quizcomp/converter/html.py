import logging
import importlib.resources
import os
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
            template_dir: typing.Union[str, None] = None,
            **kwargs: typing.Any) -> None:
        super().__init__(format, 'edq-html', template_dir = template_dir, **kwargs)

        css_content = ''

        if (template_dir is not None):
            css_path = os.path.join(template_dir, CSS_FILENAME)
            if (os.path.isfile(css_path)):
                css_content = edq.util.dirent.read_file(css_path)
            else:
                _logger.warning("Could not find CSS file: '%s'. Continuing without external CSS.", css_path)
        else:
            pathlib_path = importlib.resources.files(quizcomp.data.templates).joinpath('edq-html').joinpath(CSS_FILENAME)
            if (pathlib_path.is_file()):
                css_content = pathlib_path.read_text(encoding = edq.util.dirent.DEFAULT_ENCODING)
            else:
                _logger.warning("Could not find CSS file: '%s'. Continuing without external CSS.", pathlib_path)

        self.env.globals['css_content'] = css_content

    def finalize(self, quiz: quizcomp.model.quiz.Quiz, text: str) -> str:
        return quizcomp.util.html.clean(text, pretty = True)

class CanvasTemplateConverter(HTMLTemplateConverter):
    """
    A converter to convert a quiz to Canvas-specific HTML using templates.
    """

    def __init__(self, **kwargs: typing.Any) -> None:
        super().__init__(quizcomp.model.constants.Format.CANVAS, **kwargs)
