import argparse
import typing

import edq.util.json
import markdown_it
import mdformat_tables  # type: ignore[import-untyped] # pylint: disable=unused-import
import mdformat.plugins
import mdformat.renderer

import quizcomp.parser.common
import quizcomp.parser.math

def math_inline(node: mdformat.renderer.RenderTreeNode, md_context: mdformat.renderer.RenderContext) -> str:
    """ Render inline math. """

    context = typing.cast(quizcomp.parser.common.RenderContext, md_context.env[quizcomp.parser.common.ENV_KEY_CONTEXT])
    return quizcomp.parser.math._render_md(node.content, True, context)

def math_block(node: mdformat.renderer.RenderTreeNode, md_context: mdformat.renderer.RenderContext) -> str:
    """ Render a math block. """

    context = typing.cast(quizcomp.parser.common.RenderContext, md_context.env[quizcomp.parser.common.ENV_KEY_CONTEXT])
    return quizcomp.parser.math._render_md(node.content, False, context)

def placeholder(node: mdformat.renderer.RenderTreeNode, md_context: mdformat.renderer.RenderContext) -> str:
    """ Render an answer placeholder. """

    return f"<placeholder>{node.content}</placeholder>"

def container_block(node: mdformat.renderer.RenderTreeNode, md_context: mdformat.renderer.RenderContext) -> str:
    """ Render a container block, preserving any style applied to it. """

    if ((node.children is None) or (len(node.children) == 0)):
        return ''

    parts = []
    for child in node.children:
        parts.append(child.render(md_context))

    content = "\n\n".join(parts)

    style: typing.Dict[str, typing.Any] = node.meta.get(quizcomp.parser.common.TOKEN_META_KEY_STYLE, {})
    is_root = node.meta.get(quizcomp.parser.common.TOKEN_META_KEY_ROOT, False)

    # If this block has no style, output only its content.
    # The block markers are non-standard markdown, so there is no need to keep them.
    if (len(style) == 0):
        return content

    style_content = edq.util.json.dumps(style, indent = 4, sort_keys = True)
    content = "<style>\n" + style_content + "\n</style>\n\n" + content

    # The root block covers the whole document, so it does not need block markers.
    # Its style is placed at the top of the document.
    if (is_root):
        return content

    # Otherwise, wrap the content in block markers so the style only applies to this block.
    # Use the original markers, which already ensure that outer blocks have more colons than inner blocks.
    fence = node.markup
    return fence + "block\n\n" + content + "\n\n" + fence

class QuizComposerMDformatExtension(mdformat.plugins.ParserExtensionInterface):
    """ A plugin for out Markdown extensions. """

    CHANGES_AST = False
    POSTPROCESSORS = {}
    RENDERERS = {
        'container_block': container_block,
        'math_block': math_block,
        'math_inline': math_inline,
        'placeholder': placeholder,
    }

    @staticmethod
    def add_cli_options(parser: argparse.ArgumentParser) -> None:
        return

    @staticmethod
    def add_cli_argument_group(group: argparse._ArgumentGroup) -> None:
        return

    @staticmethod
    def update_mdit(mdit: markdown_it.MarkdownIt) -> None:
        return

def get_renderer(options: markdown_it.utils.OptionsDict) -> mdformat.renderer.MDRenderer:
    """ Get this renderer and options. """

    extensions = options.get('parser_extension', [])
    extensions += [
        mdformat_tables,
        QuizComposerMDformatExtension(),
    ]
    options['parser_extension'] = extensions

    return mdformat.renderer.MDRenderer()
