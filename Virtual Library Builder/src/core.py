"""Build native calibre searches without evaluating user input as code."""
from calibre_plugins.virtual_library_builder.i18n import _ as tr
from datetime import date
import math
import re


TEXT_TYPES = {'text', 'series', 'enumeration', 'comments'}


def fields(db):
    result = {}
    for key, meta in db.field_metadata.items():
        datatype = meta.get('datatype')
        if meta.get('search_terms') and datatype in TEXT_TYPES | {'datetime', 'int', 'float', 'rating', 'bool'}:
            if key not in {'id', 'uuid', 'path', 'sort', 'author_sort'}:
                result[key] = meta
    return result


def quote(value):
    return '"' + value.replace('\\', '\\\\').replace('"', '\\"') + '"'


def condition(field, datatype, operator, value):
    if datatype == 'bool' and operator in ('empty', 'not_empty'):
        raise ValueError(tr("For boolean fields, use Equals with Yes or No. Missing values follow calibre's boolean search settings."))
    if operator == 'empty':
        return field + ':false'
    if operator == 'not_empty':
        return field + ':true'
    value = value.strip()
    if not value:
        raise ValueError(tr('Enter a condition value.'))
    if datatype == 'bool':
        value = value.casefold()
        if value not in ('是', '否', 'true', 'false', 'yes', 'no'):
            raise ValueError(tr('For boolean fields, enter Yes or No.'))
        if operator != 'eq':
            raise ValueError(tr('Boolean fields support only Equals.'))
        return field + ':' + ('true' if value in ('是', 'true', 'yes') else 'false')
    if datatype in ('int', 'float', 'rating', 'datetime'):
        if operator not in ('eq', 'gt', 'lt'):
            raise ValueError(tr('Use Equals, Greater than / After, or Less than / Before for this field.'))
        if datatype == 'datetime':
            date.fromisoformat(value)
        else:
            number = float(value)
            if not math.isfinite(number) or (datatype == 'int' and not number.is_integer()):
                raise ValueError(tr('Enter a valid number.'))
            if datatype == 'rating' and not 0 <= number <= 5:
                raise ValueError(tr('Enter a rating from 0 to 5.'))
        return field + ':' + {'eq': '=', 'gt': '>', 'lt': '<'}[operator] + value
    if operator not in ('eq', 'contains'):
        raise ValueError(tr('Use Equals or Contains for text fields.'))
    return field + ':' + quote(('=' + value) if operator == 'eq' else ('~' + re.escape(value)))



def expression(conditions, any_match=False):
    if not conditions:
        raise ValueError(tr('Add at least one condition.'))
    return (' or ' if any_match else ' and ').join('(' + term + ')' for term in conditions)


def batch_values(db, field):
    counts = {}
    meta = fields(db)[field]
    if meta['datatype'] not in {'text', 'series', 'enumeration'}:
        raise ValueError(tr('Batch creation supports text, series and enumeration fields.'))
    for value in db.new_api.all_field_for(field, db.new_api.all_book_ids()).values():
        values = value if isinstance(value, (list, tuple, set)) else (value,)
        for term in set(str(x) for x in values if x is not None and str(x)):
            counts[term] = counts.get(term, 0) + 1
    return sorted(counts.items(), key=lambda pair: pair[0].casefold())


def plan(db, entries, conflict='skip'):
    existing = dict(db.new_api.pref('virtual_libraries', {}))
    names = set(existing)
    seen = set()
    result = []
    for name, search in entries:
        name = name.strip()
        if not name or name.startswith('*') or len(name) > 40:
            raise ValueError(tr('Names must be 1-40 characters and cannot start with *.'))
        if conflict != 'rename' and name in seen:
            raise ValueError(tr('Duplicate name in the creation list: ') + name)
        seen.add(name)
        original = name
        if conflict == 'rename':
            index = 2
            while name in names:
                suffix = ' (' + str(index) + ')'
                name = original[:40-len(suffix)] + suffix
                index += 1
        elif name in names and name not in existing:
            raise ValueError(tr('Duplicate name in the creation list: ') + name)
        status = 'skip' if name in existing and conflict == 'skip' else 'update' if name in existing else 'create'
        ids = db.new_api.search(search)
        result.append((name, search, len(ids), status))
        names.add(name)
    if not result:
        raise ValueError(tr('Select at least one value.'))
    return result


def save(db, rows, expected, rename_from=None):
    if dict(db.new_api.pref('virtual_libraries', {})) != expected:
        raise ValueError(tr('Virtual libraries changed. Preview again.'))
    updated = dict(expected)
    if rename_from is not None:
        if len(rows) != 1 or rename_from not in expected or rows[0][0] in expected:
            raise ValueError(tr('Cannot rename: the original library is missing or the new name is already used.'))
        updated.pop(rename_from)
    for name, search, count, status in rows:
        if status != 'skip':
            db.new_api.search(search)
            updated[name] = search
    order = ordered_names(db) if rename_from is not None else None
    db.new_api.set_pref('virtual_libraries', updated)
    if rename_from is not None:
        new_name = rows[0][0]
        db.new_api.set_pref('virt_libs_order', [new_name if name == rename_from else name
                                             for name in native_order(db, order)])
        hidden = db.new_api.pref('virt_libs_hidden', [])
        db.new_api.set_pref('virt_libs_hidden', [new_name if name == rename_from else name for name in hidden])
        if db.new_api.pref('virtual_lib_on_startup', '') == rename_from:
            db.new_api.set_pref('virtual_lib_on_startup', new_name)
    db.new_api.clear_search_caches()


def editable_conditions(search, metadata):
    """Only unpack expressions whose meaning we can preserve exactly."""
    atom = r'\(?([#\w]+):("(?:\\.|[^"\\])*"|[^\s()]+)\)?'
    if not re.fullmatch(atom + r'(?:\s+(?:and|or)\s+' + atom + r')*', search.strip()):
        return None
    matches = list(re.finditer(atom, search.strip()))
    joins = [search.strip()[a.end():b.start()].strip() for a, b in zip(matches, matches[1:])]
    if len(set(joins)) > 1:
        return None
    rows = []
    for match in matches:
        key, value = match.groups()
        if key not in metadata:
            return None
        datatype = metadata[key]['datatype']
        if value.startswith('"'):
            value = re.sub(r'\\([\\"])', r'\1', value[1:-1])
        if value in ('true', 'false'):
            if datatype == 'bool':
                op, value = 'eq', '是' if value == 'true' else '否'
            else:
                op, value = ('not_empty' if value == 'true' else 'empty'), ''
        elif datatype in TEXT_TYPES:
            if value.startswith('='):
                op, value = 'eq', value[1:]
            elif value.startswith('~'):
                literal = re.sub(r'\\(.)', r'\1', value[1:])
                if re.escape(literal) != value[1:]:
                    return None
                op, value = 'contains', literal
            elif value.startswith('^'):
                return None
            else:
                return None
        elif datatype in ('int', 'float', 'rating', 'datetime'):
            op = {'=': 'eq', '>': 'gt', '<': 'lt'}.get(value[:1])
            if op is None:
                return None
            value = value[1:]
        else:
            return None
        if value != value.strip():
            return None
        try:
            condition(key, datatype, op, value)
        except ValueError:
            return None
        rows.append((key, op, value))
    return rows, bool(joins and joins[0] == 'or')


def ordered_names(db):
    names = set(db.new_api.pref('virtual_libraries', {}))
    saved = db.new_api.pref('virt_libs_order', [])
    result = list(dict.fromkeys(name for name in saved if name in names))
    return result + sorted(names - set(result), key=str.casefold)


def native_order(db, names):
    saved = db.new_api.pref('virt_libs_order', [])
    all_books = saved.index('') if '' in saved else 0
    result = list(names)
    result.insert(min(all_books, len(result)), '')
    return result


def save_order(db, names, expected):
    if ordered_names(db) != expected or len(names) != len(set(names)) or set(names) != set(expected):
        raise ValueError(tr('Virtual libraries or their order changed. Reopen before moving.'))
    db.new_api.set_pref('virt_libs_order', native_order(db, names))


def advanced_condition(field, datatype, operator, value):
    if operator in ('recent_days', 'older_days', 'today', 'yesterday', 'thismonth', 'thisyear'):
        if datatype != 'datetime':
            raise ValueError(tr('Relative dates are available only for date fields.'))
        field = 'date' if field == 'timestamp' else field
        if operator in ('recent_days', 'older_days'):
            days = int(value)
            if not 1 <= days <= 365000:
                raise ValueError(tr('Enter an integer from 1 to 365000 days.'))
            return field + ':' + ('>' if operator == 'recent_days' else '<=') + str(days) + '_daysago'
        return field + ':_' + operator
    if operator == 'regex':
        re.compile(value)
        if not value:
            raise ValueError(tr('Enter a regular expression.'))
        return field + ':' + quote('~' + value)
    if operator in ('ge', 'le', 'ne') and datatype in ('datetime', 'int', 'float', 'rating'):
        term = condition(field, datatype, 'eq', value)
        return field + ':' + {'ge': '>=', 'le': '<=', 'ne': '!='}[operator] + term[len(field) + 2:]
    if operator in ('not_contains', 'ne'):
        return 'not (' + condition(field, datatype, 'contains' if operator == 'not_contains' else 'eq', value) + ')'
    return condition(field, datatype, operator, value)


def combine_search(existing, generated, mode='and'):
    if mode not in ('and', 'or', 'replace'):
        raise ValueError(tr('Unsupported combination mode.'))
    if not generated.strip():
        raise ValueError(tr('The generated condition cannot be empty.'))
    if not existing.strip() or mode == 'replace':
        return generated
    return '(' + existing.strip() + ') ' + mode + ' (' + generated + ')'


def row_expression(terms, joins):
    if not terms:
        raise ValueError(tr('Add at least one condition.'))
    result = '(' + terms[0] + ')'
    for term, join in zip(terms[1:], joins[1:]):
        if join not in ('and', 'or'):
            raise ValueError(tr('Choose Intersection or Union.'))
        result = '(' + result + ' ' + join + ' (' + term + '))'
    return result


def explicit_expression(terms, joins):
    if not terms or len(terms) != len(joins):
        raise ValueError(tr('Add at least one condition.'))
    parts = []
    depth = 0
    expecting_condition = True
    for term, join in zip(terms, joins):
        if term == ')':
            if expecting_condition or depth == 0:
                raise ValueError(tr('Group parentheses must be balanced and contain conditions.'))
            parts.append(')')
            depth -= 1
            expecting_condition = False
            continue
        if not expecting_condition:
            if join not in ('and', 'or'):
                raise ValueError(tr('Choose Intersection or Union.'))
            parts.append(' ' + join + ' ')
        if term == '(':
            parts.append('(')
            depth += 1
            expecting_condition = True
        else:
            parts.append('(' + term + ')')
            expecting_condition = False
    if depth or expecting_condition:
        raise ValueError(tr('Group parentheses must be balanced and contain conditions.'))
    return ''.join(parts)


def editable_rows(search, metadata):
    parsed = _legacy_editable_rows(search, metadata)
    # Flatten only associative legacy joins; mixed nested expressions stay in raw mode.
    if parsed is not None and len({row[3] for row in parsed[1:]}) <= 1:
        return parsed
    return None


def _legacy_editable_rows(search, metadata):
    # Recognize only flat expressions or the explicit left-to-right groups we emit.
    relative = re.fullmatch(r'\(?([#\w]+):([><=]*)(\d+_daysago|_today|_yesterday|_thismonth|_thisyear)\)?', search.strip())
    if relative:
        key, comparator, value = relative.groups()
        key = 'timestamp' if key == 'date' and 'timestamp' in metadata else key
        if key in metadata and metadata[key]['datatype'] == 'datetime':
            if value.endswith('_daysago') and comparator in ('>', '<='):
                return [(key, 'recent_days' if comparator == '>' else 'older_days', value[:-8], 'and')]
            if not comparator and value.startswith('_'):
                return [(key, value[1:], '', 'and')]
    parsed = editable_conditions(search, metadata)
    if parsed is not None:
        rows, any_match = parsed
        return [(key, op, value, 'or' if any_match else 'and') for key, op, value in rows]
    negated = re.fullmatch(r'\(?not \((.*)\)\)?', search.strip())
    if negated:
        inner = _legacy_editable_rows(negated[1], metadata)
        if inner is not None and len(inner) == 1 and inner[0][1] in ('eq', 'contains'):
            key, op, value, join = inner[0]
            return [(key, 'ne' if op == 'eq' else 'not_contains', value, join)]
    comparison = re.fullmatch(r'\(?([#\w]+):(>=|<=|!=)([^\s()]+)\)?', search.strip())
    if comparison:
        key, comparator, value = comparison.groups()
        if key in metadata and metadata[key]['datatype'] in ('int', 'float', 'rating', 'datetime'):
            op = {'>=': 'ge', '<=': 'le', '!=': 'ne'}[comparator]
            try:
                advanced_condition(key, metadata[key]['datatype'], op, value)
                return [(key, op, value, 'and')]
            except ValueError:
                pass
    regex = re.fullmatch(r'\(?([#\w]+):("(?:\\.|[^"\\])*")\)?', search.strip())
    if regex and regex[1] in metadata and metadata[regex[1]]['datatype'] in TEXT_TYPES:
        value = re.sub(r'\\([\\"])', r'\1', regex[2][1:-1])
        if value.startswith('~'):
            try:
                re.compile(value[1:])
                return [(regex[1], 'regex', value[1:], 'and')]
            except re.error:
                pass
    text = search.strip()
    if not (text.startswith('(') and text.endswith(')')):
        return None
    depth = 0
    quoted = escaped = False
    split = None
    for index, char in enumerate(text):
        if escaped:
            escaped = False
            continue
        if char == '\\':
            escaped = True
            continue
        if char == '"':
            quoted = not quoted
        if quoted:
            continue
        if char == '(':
            depth += 1
        elif char == ')':
            depth -= 1
            if depth == 0 and index != len(text) - 1:
                return None
        elif depth == 1:
            for join in (' and ', ' or '):
                if text.startswith(join, index):
                    if split is not None:
                        return None
                    split = (index, join)
    if quoted or depth != 0 or split is None:
        return None
    index, join = split
    left = _legacy_editable_rows(text[1:index], metadata)
    right = _legacy_editable_rows(text[index + len(join):-1], metadata)
    if left is None or right is None or len(right) != 1:
        return None
    key, op, value, unused = right[0]
    return left + [(key, op, value, join.strip())]
