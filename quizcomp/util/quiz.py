import typing

import edq.util.json
import edq.util.serial

import quizcomp.model.quiz

OVERRIDE_PREFIX: str = 'quiz'
""" The required prefix for override keys (e.g., `quiz.date`). """

def apply_overrides(
        quiz: quizcomp.model.quiz.Quiz,
        overrides: typing.Union[typing.Sequence[str], None],
        ) -> quizcomp.model.quiz.Quiz:
    """
    Apply overrides to the top-level fields of a quiz and return the resulting (new) quiz.
    Each override has the form `quiz.<field>=<value>`,
    where the value is parsed as JSON if possible and is otherwise treated as a string.
    """

    if ((overrides is None) or (len(overrides) == 0)):
        return quiz

    data = quiz.to_dict()

    for override in overrides:
        (field, value) = _parse_override(override)
        data[field] = value

    context = edq.util.serial.SerializationContext(base_dir = quiz.base_dir, source_path = quiz.source_path)
    return quizcomp.model.quiz.Quiz.from_dict(data, context)

def _parse_override(override: str) -> typing.Tuple[str, typing.Any]:
    """ Parse an override into a (field, value) tuple. """

    (key, separator, raw_value) = override.partition('=')
    if (len(separator) == 0):
        raise ValueError(f"Override '{override}' is not in the form '{OVERRIDE_PREFIX}.<field>=<value>'.")

    (prefix, _, field) = key.partition('.')
    if ((prefix != OVERRIDE_PREFIX) or (len(field) == 0)):
        raise ValueError(f"Override '{override}' does not start with '{OVERRIDE_PREFIX}.<field>'.")

    skip_fields = quizcomp.model.quiz.Quiz.serialization_skip_fields
    if ((skip_fields is not None) and (field in skip_fields)):
        raise ValueError(f"Override '{override}' cannot set skipped field: '{field}'.")

    try:
        value = edq.util.json.loads(raw_value)
    except ValueError:
        value = raw_value

    return field, value
