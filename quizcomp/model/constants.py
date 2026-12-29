import enum
import string
import typing

QUIZ_FILENAME: str = 'quiz.json'
QUESTION_FILENAME: str = 'question.json'

MAX_IMAGE_RENAMES: int = 1000

DEFAULT_CHOICE_BASE_LABELS: typing.List[str] = list(string.ascii_uppercase)
""" The base labels used to label choices (e.g., "A", "B", "C"). """

MAX_CHOICE_LABEL_LENGTH: int = 2
""" The longest label (counted in base labels) that will be generated for a choice. """

MAX_CHOICES: int = len(DEFAULT_CHOICE_BASE_LABELS) ** MAX_CHOICE_LABEL_LENGTH
""" The maximum number of choices that can be labeled. """

class Format(enum.Enum):
    """ Different formats that are available for output document or parser rendering. """

    CANVAS = 'canvas'
    HTML = 'html'
    JSON = 'json'
    MD = 'md'
    TEX = 'tex'
    TEXT = 'text'
    QTI = 'qti'

DOC_FORMATS: typing.List[Format] = [
    Format.CANVAS,
    Format.HTML,
    Format.JSON,
    Format.TEX,
    Format.QTI,
]
""" Format that can be used for output documents. """

PARSER_FORMATS: typing.List[Format] = [
    Format.CANVAS,
    Format.HTML,
    Format.JSON,
    Format.MD,
    Format.TEX,
    Format.TEXT,
]
""" Formats that the parser understands basic conversions to. """

class QuestionType(enum.Enum):
    """ The types of questions supported by the Quiz Composer. """

    ESSAY = 'essay'
    FIMB = 'fill_in_multiple_blanks'
    FITB = 'fill_in_the_blank'
    MATCHING = 'matching'
    MA = 'multiple_answers'
    MCQ = 'multiple_choice'
    MDD = 'multiple_dropdowns'
    NUMERICAL = 'numerical'
    SA = 'short_answer'
    TEXT_ONLY = 'text_only'
    TF = 'true_false'

def get_choice_label(index: int, max_choices: int,
        base_labels: typing.Union[typing.List[str], None] = None,
        ) -> str:
    """
    Get the label for a choice (e.g., "A", "B", "C").
    All labels generated for the same `max_choices` have the same length,
    so up to 26 choices use single letters ("A" to "Z"),
    and more than that use two letters ("AA", "AB", ..., "ZZ").
    """

    if (base_labels is None):
        base_labels = DEFAULT_CHOICE_BASE_LABELS

    max_labels = len(base_labels) ** MAX_CHOICE_LABEL_LENGTH

    if ((max_choices < 1) or (max_choices > max_labels)):
        raise ValueError(f"The number of choices must be between 1 and {max_labels}, found {max_choices}.")

    if ((index < 0) or (index >= max_choices)):
        raise ValueError(f"Choice index must be between 0 and {max_choices - 1}, found {index}.")

    num_characters = len(base_labels)

    # Find how many letters are needed so that every choice gets a label of the same length.
    length = 1
    while ((num_characters ** length) < max_choices):
        length += 1

    letters = []
    for _ in range(length):
        (index, remainder) = divmod(index, num_characters)
        letters.append(base_labels[remainder])

    return ''.join(reversed(letters))
