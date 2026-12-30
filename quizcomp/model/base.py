import copy
import logging
import math
import mimetypes
import os
import re
import typing
import urllib.parse

import edq.net.request
import edq.util.json
import edq.util.serial

import quizcomp.model.config
import quizcomp.model.constants
import quizcomp.model.errors
import quizcomp.parser.document

_logger = logging.getLogger(__name__)

DEFAULT_AVAILABLE_POINTS: int = 0
""" The default available points for an object. """

OVERRIDES_CONTEXT_KEY: str = 'overrides'
""" The key in SerializationContext.extra used to store deserialization overrides. """

class CoreType(edq.util.serial.DictConverter):
    """
    The base class for concepts that are considered "core types" to the quiz composer.
    This includes things like quizzes, variants, groups, and questions.
    Core types are generally serializable and should be aware of their base dir (for path resolution).
    """

    serialization_omit_none = True
    serialization_omit_empty = True
    serialization_error_class = quizcomp.model.errors.QuizValidationError
    serialization_skip_fields = {
        'base_dir',
        'parent',
        'source_path',
    }

    def __init__(self,
            base_dir: typing.Union[str, None] = None,
            source_path: typing.Union[str, None] = None,
            name: typing.Union[str, None] = None,
            parent: typing.Union['CoreType', None] = None,
            children: typing.Union[typing.Sequence['CoreType'], None] = None,
            points: typing.Union[float, int, None] = None,
            lms_id: typing.Union[str, None] = None,
            attributes: typing.Union[typing.Dict[str, edq.util.serial.PODType], None] = None,
            attributes_first: typing.Union[typing.Dict[str, edq.util.serial.PODType], None] = None,
            attributes_last: typing.Union[typing.Dict[str, edq.util.serial.PODType], None] = None,
            hints: typing.Union[typing.Dict[str, edq.util.serial.PODType], None] = None,
            hints_first: typing.Union[typing.Dict[str, edq.util.serial.PODType], None] = None,
            hints_last: typing.Union[typing.Dict[str, edq.util.serial.PODType], None] = None,
            style: typing.Union[typing.Dict[str, edq.util.serial.PODType], None] = None,
            style_first: typing.Union[typing.Dict[str, edq.util.serial.PODType], None] = None,
            style_last: typing.Union[typing.Dict[str, edq.util.serial.PODType], None] = None,
            context: typing.Union[edq.util.serial.SerializationContext, None] = None,
            **kwargs: typing.Any) -> None:
        if (base_dir is None):
            if (context is not None):
                base_dir = context.base_dir
            else:
                base_dir = '.'

        self.base_dir: str = os.path.abspath(base_dir)
        """ The base directory for any relative paths this object needs to resolve. """

        if ((source_path is None) and (context is not None)):
            source_path = context.source_path

        if ((source_path is not None) and (not os.path.isabs(source_path))):
            source_path = os.path.abspath(os.path.join(self.base_dir, source_path))

        self.source_path: typing.Union[str, None] = source_path
        """ If we are reading from a file, this attribute should be the absolute path to that file. """

        if ((name is not None) and (len(name) == 0)):
            name = None

        self.name: typing.Union[str, None] = name
        """
        The name of this object.
        If not specified, general names or names derived from parents will be used.
        """

        self.parent: typing.Union['CoreType', None] = parent
        """
        The parent/container fr this object.
        The general pattern is: Quiz -> Variant -> Group -> Question.
        """

        if (children is None):
            children = []

        self.children: typing.List['CoreType'] = list(children)
        """
        Children of this object.
        The general pattern is: Quiz -> Variant -> Group -> Question.
        """

        # Set the parent of the childen to self.
        for child in self.children:
            child.parent = self

        if ((points is not None) and (points < 0)):
            raise quizcomp.model.errors.QuizValidationError(f"Points must be either null/None or non-negative, found: {points}.", context = self)

        if (points is not None):
            points = float(points)
            if (math.isclose(points, int(points))):
                points = int(points)

        self.points: typing.Union[float, int, None] = points
        """
        The number of points associated with this object.
        This means different things depending on the context, e.g.,
        for a question it is the number of available points,
        and for a group it is the number of points for each question in the group.
        """

        self.lms_id: typing.Union[str, None] = lms_id
        """ An ID to tie this object to an LMS (e.g. Moodle or Canvas). """

        if (attributes is None):
            attributes = {}

        attributes.update(kwargs)

        self.attributes: typing.Dict[str, edq.util.serial.PODType] = attributes.copy()
        """
        General attributes for this object.
        Attributes are well-defined configurations for objects.
        Attributes will always be observed (as long as the current version supports them).
        """

        if (attributes_first is None):
            attributes_first = {}

        self.attributes_first: typing.Dict[str, edq.util.serial.PODType] = attributes_first.copy()
        """ Attributes to pass along to the first child of this object. """

        if (attributes_last is None):
            attributes_last = {}

        self.attributes_last: typing.Dict[str, edq.util.serial.PODType] = attributes_last.copy()
        """ Attributes to pass along to the last child of this object. """

        if (hints is None):
            hints = {}

        self.hints: typing.Dict[str, edq.util.serial.PODType] = hints.copy()
        """
        Hints for this objects.
        Hints generally affect layout for specific templates.
        Hints may be ignored.
        """

        if (hints_first is None):
            hints_first = {}

        self.hints_first: typing.Dict[str, edq.util.serial.PODType] = hints_first.copy()
        """ Hints to pass along to the first child of this object. """

        if (hints_last is None):
            hints_last = {}

        self.hints_last: typing.Dict[str, edq.util.serial.PODType] = hints_last.copy()
        """ Hints to pass along to the last child of this object. """

        if (style is None):
            style = {}

        self.style: typing.Dict[str, edq.util.serial.PODType] = style.copy()
        """
        Styling rules for this object.
        Style may be defined in text or in JSON.
        """

        if (style_first is None):
            style_first = {}

        self.style_first: typing.Dict[str, edq.util.serial.PODType] = style_first.copy()
        """ Styles to pass along to the first child of this object. """

        if (style_last is None):
            style_last = {}

        self.style_last: typing.Dict[str, edq.util.serial.PODType] = style_last.copy()
        """ Styles to pass along to the last child of this object. """

    def child_count(self) -> int:
        """ Get the number of children for this object. """

        return len(self.children)

    def get_name(self,
            default: str = '',
            check_parent: bool = True,
            shorten_only_children: bool = True,
            ) -> str:
        """
        Get the name of this object.
        If no name is set and `check_parent` is True, then a generic name based off of the child's position within the parent will be used;
        otherwise, the default will be used.
        """

        if (self.name is not None):
            return self.name

        if (self.parent is None):
            return default

        parent_name = self.parent.get_name()
        if (shorten_only_children and (len(self.parent.children) == 1)):
            return parent_name

        child_index = self.get_parent_index()
        if (child_index is None):
            return default

        return f"{self.parent.get_name()} - {type(self).__name__} {quizcomp.model.constants.DEFAULT_CHOICES[child_index]}"

    def get_parent_index(self) -> typing.Union[int, None]:
        """ Get the index of this child within the parent's children (or None if there is no parent). """

        if (self.parent is None):
            return None

        for (i, child) in enumerate(self.parent.children):
            if (child is self):
                return i

        raise quizcomp.model.errors.QuizValidationError('Parent does not contain self as a child.', context = self)

    def collect_documents(self) -> typing.List[quizcomp.parser.document.ParsedDocument]:
        """
        Collect documents for this object only (does not include any children).
        Use collect_all_documents() if you want child documents as well.
        """

        return []

    def collect_all_documents(self) -> typing.List[quizcomp.parser.document.ParsedDocument]:
        """ Collect all documents for this object and all children. """

        documents = self.collect_documents()
        for child in self.children:
            documents += child.collect_all_documents()

        return documents

    def get_points(self, check_children: bool = True) -> typing.Union[float, int]:
        """
        Get the total points available for this object.

        This is computes as follows:
        1) If a value (`points` field) is explicitly set, then return that.
        2) If we have a parent, then ask them to compute points for is (via get_child_points()).
        3) If we have children, then sum up their points.
        4) Use DEFAULT_AVAILABLE_POINTS.
        """

        if (self.points is not None):
            return self.points

        if (self.parent is not None):
            return self.parent.get_child_points()

        if (check_children and (self.child_count() > 0)):
            total = 0.0
            for child in self.children:
                total += child.get_points()

            if (math.isclose(total, int(total))):
                total = int(total)

            return total

        # Finally, return default.
        return DEFAULT_AVAILABLE_POINTS

    def get_child_points(self) -> typing.Union[float, int]:
        """
        Get the points available for a child of this object.
        By default, this is the number of available points divided evenly amongst the children.
        If no point configuration can be found, DEFAULT_AVAILABLE_POINTS should be returned.
        """

        split = 1.0
        if (self.children is not None):
            split = float(self.child_count())

        # Make sure to not try to use the children to compute the available points.
        value = self.get_points(check_children = False) / split
        if (math.isclose(value, int(value))):
            value = int(value)

        return value

    def get_display_points(self) -> str:
        """
        Return the output of get_points() rounded and formatted.
        """

        precision = int(self.get_config(quizcomp.model.config.OPTION_POINT_PRECISION))  # type: ignore[arg-type]

        points = self.get_points()

        if (precision <= 0):
            return str(int(points))

        points = round(points, precision)
        return str(points)

    def get_attribute(self, key: str, default_value: edq.util.serial.PODType) -> edq.util.serial.PODType:
        """
        Get an attribute value from this object or a parent.
        If the key does not exist (or the value is None), return the given default.
        """

        value = self._get_hierarchical_value('attributes', key)
        if (value is None):
            return default_value

        return value

    def get_hint(self, key: str, default_value: edq.util.serial.PODType) -> edq.util.serial.PODType:
        """
        Get a hint value from this object or a parent.
        If the key does not exist (or the value is None), return the given default.
        """

        value = self._get_hierarchical_value('hints', key)
        if (value is None):
            return default_value

        return value

    def get_style(self, key: str, default_value: edq.util.serial.PODType) -> edq.util.serial.PODType:
        """
        Get a style value from this object or a parent.
        If the key does not exist (or the value is None), return the given default.
        """

        value = self._get_hierarchical_value('style', key)
        if (value is None):
            return default_value

        return value

    def get_config(self,
            option: quizcomp.model.config.Option,
            default_override: typing.Union[edq.util.serial.PODType, None] = None,
            ) -> typing.Union[edq.util.serial.PODType, None]:
        """
        Get a value for a configuration option.
        If the key does not exist (or the value is None), return the specified default.

        Python callers should prefer this method, as mistakes can be caught by the type checker.
        """

        value = self._get_hierarchical_value(option.value_type, option.key)
        if (value is None):
            if (default_override is not None):
                return default_override

            return option.default_value

        return value

    def get_known_config(self,
            key: str,
            default_override: typing.Union[edq.util.serial.PODType, None] = None,
            value_type: typing.Union[str, None] = None,
            ) -> typing.Union[edq.util.serial.PODType, None]:
        """
        Get a value for a known configuration option by key.
        If the key does not exist (or the value is None), return the specified default.

        Non-Python callers will find this method useful.
        """

        option = quizcomp.model.config.get_known_option(key, value_type = value_type)
        if (option is None):
            return default_override

        return self.get_config(option, default_override = default_override)

    def _get_hierarchical_value(self, value_type: str, key: str,
            child: typing.Union['CoreType', None] = None,
            ) -> typing.Union[edq.util.serial.PODType, None]:
        """
        Get a value from either self or a parent (which may check its parent and so on).
        Return None if no value is found.

        If a value is passed for `child`, that value will be checked to see if it is the first or last child of this object,
        which will then prompt for checking in the `_first` and `_last` containers.
        `_first` and `_last` values will override base values.
        Only children will favor `_last` if both are present.

        The full order is: self, parent (first child), parent (last child), parent, gradnparent (first child), ...
        """

        if (not hasattr(self, value_type)):
            raise ValueError(f"Unknown value type: '{value_type}'.")

        container = getattr(self, value_type)

        found = False
        value = None

        # Check for the value normally.
        if (key in container):
            found = True
            value = container[key]

        # Check if the given child is present.
        if ((child is not None) and (child in self.children)):
            child_index = self.children.index(child)

            # Check if the child is a first.
            if (child_index == 0):
                context_container = getattr(self, value_type + '_first')
                if ((context_container is not None) and (key in context_container)):
                    found = True
                    value = context_container[key]

            # Check if the child is a last.
            if (child_index == (self.child_count() - 1)):
                context_container = getattr(self, value_type + '_last')
                if ((context_container is not None) and (key in context_container)):
                    found = True
                    value = context_container[key]

        if (found):
            return value

        # No value found here, and no parents.
        if (self.parent is None):
            return None

        # No value found here, check the parent (using ourself as the context child).
        return self.parent._get_hierarchical_value(value_type, key, child = self)

    def to_path(self,
            path: str,
            context: typing.Union[edq.util.serial.SerializationContext, None] = None,
            ) -> None:
        if (context is None):
            context = edq.util.serial.SerializationContext()

        context.json_options.setdefault('indent', 4)

        super().to_path(path, context)

    def to_dir(self,
            base_dir: str,
            fetch_images: bool = True,
            context: typing.Union[edq.util.serial.SerializationContext, None] = None,
            **kwargs: typing.Any) -> None:
        """
        Write this object to the given directory.
        This is different than to_path(), as that function just serializes the to a single JSON file,
        whereas this method writes a directory in the Quiz Composer style.
        """

    def fetch_and_update_images(self, image_dirname: str = 'images') -> None:
        """
        Collect all the images for this object (not including children),
        place them in the os.path.join(self.base_dir, image_dirname),
        and update all documents with the new path.
        """

        # {old source: new source, ...}
        new_sources = {}

        out_dir = os.path.join(self.base_dir, image_dirname)

        for document in self.collect_documents():
            modified_tokens = False
            for image_token in document.collect_images():
                source = image_token.attrGet('src')
                if ((source is None) or len(str(source)) == 0):
                    _logger.warning("Could not locate image source for '%s'.", image_token.content)

                source = str(source)
                if (source not in new_sources):
                    filename = self._fetch_image(source, out_dir, document.context.base_dir)
                    new_sources[source] = f"{image_dirname}/{filename}"

                image_token.attrSet('src', new_sources[source])

            if (modified_tokens):
                document.tokens_updated()

    def _fetch_image(self, source: str, out_dir: str, base_dir: str) -> str:
        """
        Fetch an image and return its new filename.
        """

        edq.util.dirent.mkdir(out_dir)

        is_http = re.match(r'^http(s)?://', source)
        if (is_http):
            url_path = urllib.parse.urlsplit(source).path
            filename = url_path.split('/')[-1]
        else:
            filename = os.path.basename(source)

        (basename, ext) = os.path.splitext(filename)
        path = os.path.join(out_dir, filename)

        count = 0
        while (os.path.exists(path)):
            filename = f"{basename}_{count:03d}{ext}"
            path = os.path.join(out_dir, filename)
            count += 1

            if (count >= quizcomp.model.constants.MAX_IMAGE_RENAMES):
                raise quizcomp.model.errors.QuizValidationError(f"Cannot create unique filename for image: '{source}'.", context = self)

        if (is_http):
            response, _ = edq.net.request.make_get(source)

            # If the image source did not include an extension, try to parse one from the HTTP request.
            if (len(ext) == 0):
                new_ext = mimetypes.guess_extension(response.headers.get('content-type', None))  # type: ignore[arg-type]
                if (new_ext is not None):
                    filename += new_ext
                    path = os.path.join(out_dir, filename)

            edq.util.dirent.write_file_bytes(path, response.content)
        else:
            if (not os.path.isabs(source)):
                source = os.path.join(base_dir, source)

            source = os.path.abspath(source)
            edq.util.dirent.copy(source, path)

        return filename

    @classmethod
    def prep_init_data(cls,
            data: typing.Dict[str, typing.Any],
            context: typing.Union[edq.util.serial.SerializationContext, None] = None,
            ) -> typing.Dict[str, typing.Any]:
        if (context is None):
            context = edq.util.serial.SerializationContext()

        overrides = context.extra.get(OVERRIDES_CONTEXT_KEY, None)
        if (overrides is not None):
            target_overrides = overrides.get(cls.__name__.lower(), None)
            if (target_overrides is not None):
                for (field, value) in target_overrides.items():
                    data[field] = value

        return super().prep_init_data(data, context)

    @classmethod
    def parse_overrides(cls,
            raw_overrides: typing.Union[typing.Sequence[str], None],
            ) -> typing.Dict[str, typing.Dict[str, typing.Any]]:
        """
        Parse override strings of the form `<type>.<field>=<value>` into a dict
        keyed by lower-case core type name (e.g., 'quiz', 'group', 'question').
        Values are parsed as JSON when possible and otherwise treated as strings.
        """

        overrides: typing.Dict[str, typing.Dict[str, typing.Any]] = {}
        if ((raw_overrides is None) or (len(raw_overrides) == 0)):
            return overrides

        skip_fields = cls.serialization_skip_fields

        for raw_override in raw_overrides:
            (key, separator, raw_value) = raw_override.partition('=')
            if (len(separator) == 0):
                raise ValueError(f"Override '{raw_override}' is not in the form '<type>.<field>=<value>'.")

            (target, dot, field) = key.partition('.')
            if ((len(dot) == 0) or (len(target) == 0) or (len(field) == 0)):
                raise ValueError(f"Override '{raw_override}' does not start with '<type>.<field>'.")

            if ((skip_fields is not None) and (field in skip_fields)):
                raise ValueError(f"Override '{raw_override}' cannot set skipped field: '{field}'.")

            try:
                value = edq.util.json.loads(raw_value)
            except ValueError:
                value = raw_value

            target = target.lower()
            if (target not in overrides):
                overrides[target] = {}

            overrides[target][field] = value

        return overrides

    def copy(self, context: typing.Union[edq.util.serial.SerializationContext, None] = None) -> 'CoreType':
        return copy.deepcopy(self)
