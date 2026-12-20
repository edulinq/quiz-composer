import typing

import edq.util.json
import edq.util.serial

import quizcomp.model.quiz

OVERRIDE_PREFIX: str = 'quiz'
""" The required prefix for override keys (e.g., `quiz.date`). """

OVERRIDE_FIELDS: typing.Dict[str, typing.Tuple[type, ...]] = {
    'allowed_attempts': (int,),
    'assignment_group': (str,),
    'attributes': (dict,),
    'course_name': (str,),
    'date': (float, int, str),
    'hide_results': (str,),
    'hints': (dict,),
    'lms_id': (str,),
    'name': (str,),
    'points': (float, int),
    'practice': (bool,),
    'publish': (bool,),
    'scoring_policy': (str,),
    'show_correct_answers': (bool,),
    'style': (dict,),
    'term_name': (str,),
    'time_limit_mins': (int,),
    'version': (str,),
}
""" The top-level quiz fields that may be overridden, and the types their raw values may have. """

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
    if (prefix != OVERRIDE_PREFIX):
        raise ValueError(f"Override '{override}' does not start with '{OVERRIDE_PREFIX}.'.")

    if (field not in OVERRIDE_FIELDS):
        raise ValueError(f"Override '{override}' has an unknown quiz field: '{field}'.")

    try:
        value = edq.util.json.loads(raw_value)
    except ValueError:
        value = raw_value

    # Bools are ints in Python, so they need to be explicitly checked.
    allowed_types = OVERRIDE_FIELDS[field]
    if ((not isinstance(value, allowed_types)) or (isinstance(value, bool) and (bool not in allowed_types))):
        raise ValueError(f"Override '{override}' has a value of the wrong type for field '{field}', found '{type(value).__name__}'.")

    return field, value
