"""
Customize an argument parser for the Quiz Composer.
"""

import argparse
import os
import typing

import edq.core.argparser
import edq.util.dirent

import quizcomp
import quizcomp.external.katex
import quizcomp.external.latex

CONFIG_FILENAME: str = 'edq-quiz-composer.json'

def get_parser(description: str,
        version: str = quizcomp.__version__,
        include_net: bool = False,
        include_katex: bool = False,
        include_latex: bool = False,
        include_template_dir: bool = False,
        ) -> argparse.ArgumentParser:
    """
    Get an argument parser specialized for the Quiz Composer.
    """

    config_options = {
        'config_filename': CONFIG_FILENAME,
    }

    # Some arguments (e.g., the template dir) may be added more than once,
    # so let later definitions replace earlier ones.
    argparse_options = {
        'conflict_handler': 'resolve',
    }

    parser = edq.core.argparser.get_default_parser(
            description,
            version = f"v{version}",
            include_net = include_net,
            config_options = config_options,
            argparse_options = argparse_options,
    )

    if (include_katex):
        parser.register_callbacks('katex', quizcomp.external.katex.set_cli_args, quizcomp.external.katex.init_from_args)

    if (include_latex):
        parser.register_callbacks('latex', quizcomp.external.latex.set_cli_args, quizcomp.external.latex.init_from_args)

    if (include_template_dir):
        add_template_dir_arg(parser)

    return typing.cast(argparse.ArgumentParser, parser)

def add_out_arg(
        parser: argparse.ArgumentParser,
        default_filename: str,
        name: str = 'out',
        dest: str = 'out',
        default: str = '.',
        ) -> None:
    """
    Add a standard output path argument to an argparse parser.
    Sibling to resolve_out_arg().
    """

    parser.add_argument(f'--{name}', dest = dest,
        action = 'store', type = str, default = default,
        help = ('The path specifying where to put the output.'
                + f' If the path points to an existing dir, the result will be written to `<{name}>/{default_filename}`.'
                + ' If the path point to an existing file, the file will be overwritten with the result.'
                + ' If the path points to a non-existing dir (denoted with a trailing path separator (e.g., slash)),'
                + ' the dir will be created and the output will be written as it is to an existing dir.'
                + ' Finally if the path does not exist, the result will be written to the full path (creating any parent directories along the way).'
                + ' (default: %(default)s).'))

def add_template_dir_arg(parser: argparse.ArgumentParser) -> None:
    """
    Add a standard argument for using a custom template dir to an argparse parser.
    """

    parser.add_argument('--template-dir', dest = 'template_dir',
        action = 'store', type = str, default = None,
        help = 'Load templates from this dir instead of using the builtin templates (default: %(default)s).')

def resolve_out_arg(raw_path: str, default_filename: str) -> str:
    """
    Resolve the out argument with the semantics of add_out_arg(),
    and return a resolved normalized path.
    """

    path = os.path.abspath(raw_path)

    if (os.path.isfile(path)):
        return path
    elif (os.path.isdir(path)):
        return os.path.join(path, default_filename)
    elif (raw_path.endswith(os.sep)):
        edq.util.dirent.mkdir(path)
        return os.path.join(path, default_filename)
    else:
        edq.util.dirent.mkdir(os.path.dirname(path))
        return path
