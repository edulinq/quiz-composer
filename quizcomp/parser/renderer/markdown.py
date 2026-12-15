import argparse
import typing

import edq.util.json

import markdown_it
import mdformat_tables  # type: ignore[import-untyped] # pylint: disable=unused-import
import mdformat.plugins
import mdformat.renderer

import quizcomp.parser.common
import quizcomp.parser.math

ENV_KEY_BLOCK_DEPTH: str = 'qc_md_block_depth'
""" The env key that tracks the number of open styled blocks. """

MIN_BLOCK_FENCE_LENGTH: int = 3
MAX_BLOCK_FENCE_LENGTH: int = 10
""" Blocks can use between 3 and 10 colons, and outer blocks must use more colons than inner blocks. """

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
    """ Render a container block. """

    context = typing.cast(quizcomp.parser.common.RenderContext, md_context.env[quizcomp.parser.common.ENV_KEY_CONTEXT])

    # Track how many styled blocks (outside of the root block) are currently open.
    block_depth = md_context.env.get(ENV_KEY_BLOCK_DEPTH, 0)
    md_context.env[ENV_KEY_BLOCK_DEPTH] = block_depth

    is_root = bool(node.meta.get(quizcomp.parser.common.TOKEN_META_KEY_ROOT, False))
    block_style = node.meta.get(quizcomp.parser.common.TOKEN_META_KEY_STYLE, None)
    if (block_style is None):
        block_style = {}

    # Blocks without their own style do not need to be kept, since blocks are non-standard markdown.
    keep_block = ((not is_root) and (len(block_style) > 0))

    if (keep_block):
        md_context.env[ENV_KEY_BLOCK_DEPTH] = block_depth + 1

    parts = []
    for child in node.children:
        parts.append(child.render(md_context))

    md_context.env[ENV_KEY_BLOCK_DEPTH] = block_depth

    content = "\n\n".join([part for part in parts if (len(part) > 0)])

    # The root block also carries any style passed in through the render context.
    style = block_style
    if (is_root and (len(context.style) > 0)):
        style = dict(context.style)
        style.update(block_style)

    if (len(style) > 0):
        style_block = _render_style_block(style)
        if (len(content) > 0):
            content = style_block + "\n\n" + content
        else:
            content = style_block

    if (keep_block):
        fence = ':' * max(MIN_BLOCK_FENCE_LENGTH, MAX_BLOCK_FENCE_LENGTH - block_depth)
        content = fence + "block\n" + content + "\n" + fence

    return content

def _render_style_block(style: typing.Dict[str, typing.Any]) -> str:
    """ Render a style dict as a style block. """

    content = edq.util.json.dumps(style, indent = 4, sort_keys = True)
    return "<style>\n" + content + "\n</style>"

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
