"""
Customize an argument parser for the Quiz Composer.
"""

import argparse
import copy
import os
import typing

import edq.core.argparser
import edq.util.dirent

import quizcomp
import quizcomp.external.katex
import quizcomp.external.latex
import quizcomp.model.base

CONFIG_FILENAME: str = 'edq-quiz-composer.json'

def get_parser(description: str,
        version: str = quizcomp.__version__,
        include_net: bool = False,
        include_katex: bool = False,
        include_latex: bool = False,
        include_overrides: bool = False,
        ) -> argparse.ArgumentParser:
    """
    Get an argument parser specialized for the Quiz Composer.
    """

    config_options = {
        'config_filename': CONFIG_FILENAME,
    }

    parser = edq.core.argparser.get_default_parser(
            description,
            version = f"v{version}",
            include_net = include_net,
            config_options = config_options,
    )

    if (include_katex):
        parser.register_callbacks('katex', quizcomp.external.katex.set_cli_args, quizcomp.external.katex.init_from_args)

    if (include_latex):
        parser.register_callbacks('latex', quizcomp.external.latex.set_cli_args, quizcomp.external.latex.init_from_args)

    if (include_overrides):
        parser.register_callbacks('overrides', _set_override_cli_args, _init_overrides_from_args)

    return typing.cast(argparse.ArgumentParser, parser)

class OverrideAction(argparse.Action):
    """ Parse and validate repeatable `<type>.<field>=<value>` CLI override arguments into a dict. """

    def __call__(self,
            parser: argparse.ArgumentParser,
            namespace: argparse.Namespace,
            values: typing.Any,
            option_string: typing.Union[str, None] = None,
            ) -> None:
        if (not isinstance(values, str)):
            raise ValueError(f"Override value must be a string, found '{type(values)}'.")

        overrides = getattr(namespace, self.dest, None)
        if (overrides is None):
            overrides = {}
        else:
            overrides = copy.deepcopy(overrides)

        quizcomp.model.base.CoreType.add_override(overrides, values)
        setattr(namespace, self.dest, overrides)

def _set_override_cli_args(parser: argparse.ArgumentParser, extra_state: typing.Dict[str, typing.Any]) -> None:
    """ Register the repeatable `--override` CLI argument on the parser. """

    allowed_types = ', '.join(sorted(quizcomp.model.base.ALLOWED_OVERRIDE_TYPES))
    parser.add_argument('--override', dest = 'overrides', metavar = '<TYPE>.<FIELD>=<VALUE>',
        action = OverrideAction, type = str, default = None,
        help = ('Override a field using <type>.<field>=<value>'
                + f' where <type> is one of ({allowed_types})'
                + ' and additional dots descend into nested fields'
                + ' (e.g., quiz.date=2026-07-17, quiz.hints.inline=true, question.points=5; may be repeated).'))

def _init_overrides_from_args(
        parser: argparse.ArgumentParser,
        args: argparse.Namespace,
        extra_state: typing.Dict[str, typing.Any],
        ) -> None:
    """ Ensure `args.overrides` is always initialized to an independent dict after parsing. """

    if (getattr(args, 'overrides', None) is None):
        setattr(args, 'overrides', {})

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
