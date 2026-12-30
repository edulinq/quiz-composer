"""
Parse a single quiz and output the results of the parse.
"""

import argparse
import os
import random
import sys

import edq.util.serial

import quizcomp.cli.parser
import quizcomp.converter.convert
import quizcomp.model.base
import quizcomp.model.constants
import quizcomp.model.quiz

def run_cli(args: argparse.Namespace) -> int:
    """ Run the CLI. """

    if (not os.path.exists(args.path)):
        raise ValueError(f"Provided quiz path '{args.path}' does not exist.")

    if (not os.path.isfile(args.path)):
        raise ValueError(f"Provided quiz path '{args.path}' is not a file.")

    seed = args.seed
    if (seed is None):
        seed = random.randint(0, 2**64)

    overrides = quizcomp.model.base.CoreType.parse_overrides(args.overrides)
    context = edq.util.serial.SerializationContext(extra = {quizcomp.model.base.OVERRIDES_CONTEXT_KEY: overrides})
    quiz = quizcomp.model.quiz.Quiz.from_path(args.path, context = context)
    if (args.no_shuffle):
        quiz.attributes['shuffle_answers'] = False  # pylint: disable=no-member

    variant = quiz.create_variant(all_questions = args.all_questions, seed = seed)  # pylint: disable=no-member
    content = quizcomp.converter.convert.convert_variant(
            variant,
            format = quizcomp.model.constants.Format(args.format),
            constructor_args = {'answer_key': args.answer_key})

    print(content)

    return 0

def main() -> int:
    """ Get a parser, parse the args, and call run. """

    return run_cli(_get_parser().parse_args())

def _get_parser() -> argparse.ArgumentParser:
    """ Get the parser. """

    parser = quizcomp.cli.parser.get_parser(__doc__.strip(),
        include_katex = True,
        include_overrides = True,
    )

    parser.add_argument('path', metavar = 'PATH',
        type = str,
        help = 'The path to a quiz json file.')

    parser.add_argument('--format',
        action = 'store', type = str, default = quizcomp.model.constants.Format.JSON,
        choices = [choice.value for choice in quizcomp.converter.convert.SUPPORTED_FORMATS],
        help = 'Output the parsed document in this format (default: %(default)s).')

    parser.add_argument('--key', dest = 'answer_key',
        action = 'store_true', default = False,
        help = 'Generate an answer key instead of a blank quiz (default: %(default)s).')

    parser.add_argument('--all-questions', dest = 'all_questions',
        action = 'store_true', default = False,
        help = 'Include every question for each group (instead of the amount listed under `pick_count`) (default: %(default)s).')

    parser.add_argument('--no-shuffle', dest = 'no_shuffle',
        action = 'store_true', default = False,
        help = "Don't shuffle any question answers. (default: %(default)s).")

    parser.add_argument('--seed', dest = 'seed',
        action = 'store', type = int, default = None,
        help = 'The random seed to use (defaults to a random seed).')

    return parser

if (__name__ == '__main__'):
    sys.exit(main())
