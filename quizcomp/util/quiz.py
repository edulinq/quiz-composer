import enum
import typing

import edq.util.json
import edq.util.serial
import edq.util.time

import quizcomp.model.base
import quizcomp.model.quiz

def apply_overrides(
        quiz: quizcomp.model.quiz.Quiz,
        overrides: typing.Union[typing.Sequence[str], None],
        ) -> quizcomp.model.quiz.Quiz:
    """ Apply CLI overrides to top-level quiz fields. """

    if (not overrides):
        return quiz

    field_types = _get_field_types()

    for override in overrides:
        (key, separator, raw_value) = override.partition('=')
        if ((not separator) or (not key)):
            raise ValueError(f"Invalid override '{override}': expected KEY=VALUE.")

        path = key.split('.')
        if ((len(path) != 2) or (path[0] != 'quiz') or (not path[1])):
            raise ValueError(f"Invalid override '{override}': expected quiz.<field>=<value>.")

        field = path[1]
        if (field not in field_types or field in {'base_dir', 'source_path', 'parent', 'children', 'context'}):
            raise ValueError(f"Unknown quiz field '{field}' in override '{override}'.")

        try:
            value = edq.util.json.loads(raw_value)
        except ValueError:
            value = raw_value

        try:
            _validate_override_value(value, field_types[field], field)
        except (TypeError, ValueError) as ex:
            raise ValueError(f"Invalid value for override '{override}': {ex}") from ex

        data = quiz.to_dict()
        data[field] = value
        context = edq.util.serial.SerializationContext(base_dir = quiz.base_dir, source_path = quiz.source_path)

        try:
            quiz = quizcomp.model.quiz.Quiz.from_dict(data, context)
        except (OverflowError, TypeError, ValueError, AttributeError) as ex:
            raise ValueError(f"Invalid value for override '{override}': {ex}") from ex

    return quiz

def _get_field_types() -> typing.Dict[str, typing.Any]:
    """ Get the supported quiz fields and their constructor types. """

    base_types = typing.get_type_hints(
        quizcomp.model.base.CoreType.__init__,
        globalns = vars(quizcomp.model.base),
        localns = {'PODType': edq.util.serial.PODType, 'CoreType': quizcomp.model.base.CoreType},
    )
    quiz_types = typing.get_type_hints(quizcomp.model.quiz.Quiz.__init__)

    field_types = {key: value for (key, value) in base_types.items() if key not in {'kwargs', 'return'}}
    field_types.update({key: value for (key, value) in quiz_types.items() if key not in {'kwargs', 'return'}})
    return field_types

def _validate_override_value(value: typing.Any, field_type: typing.Any, field: str) -> None:
    """ Validate an override's input type; Quiz.from_dict() handles conversion. """

    if (typing.get_origin(field_type) is typing.Union):
        if (any(_matches_override_type(value, candidate) for candidate in typing.get_args(field_type))):
            return
    elif (_matches_override_type(value, field_type)):
        return

    raise ValueError(f"Value {value!r} is not valid for field '{field}'.")

def _matches_override_type(value: typing.Any, field_type: typing.Any) -> bool:
    """ Check whether a raw JSON value is an accepted input for a model field. """

    if (field_type is typing.Any):
        return True

    if (isinstance(field_type, typing.ForwardRef) and field_type.__forward_arg__ == 'PODType'):
        return (value is None) or isinstance(value, (bool, float, int, str, list, dict))

    if (field_type is edq.util.time.Timestamp):
        return (not isinstance(value, bool)) and isinstance(value, (int, float, str))

    if (isinstance(field_type, type) and issubclass(field_type, enum.Enum)):
        return isinstance(value, str)

    origin = typing.get_origin(field_type)
    if (origin is list):
        return isinstance(value, list)
    if (origin is dict):
        return isinstance(value, dict)
    if (origin is typing.Sequence):
        return isinstance(value, (list, tuple))

    if (field_type is bool):
        return isinstance(value, bool)
    if (field_type is int):
        return isinstance(value, int) and not isinstance(value, bool)
    if (field_type is float):
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if (field_type is str):
        return isinstance(value, str)

    if (isinstance(field_type, type) and issubclass(field_type, edq.util.serial.DictDeserializer)):
        return isinstance(value, dict)

    if (isinstance(field_type, type)):
        return isinstance(value, field_type)

    return False
