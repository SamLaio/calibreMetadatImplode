"""Scoped metadata edits: preserve unrelated values and reject stale previews."""
from calibre_plugins.tag_cloud.i18n import _ as tr
from copy import deepcopy
from dataclasses import dataclass
from datetime import datetime
from math import isfinite
import re

from calibre.utils.localization import _, canonicalize_lang
from calibre_plugins.tag_cloud.core import field_terms


WRITABLE = {'title', 'authors', 'tags', 'publisher', 'series', 'rating', 'pubdate',
            'timestamp', 'comments', 'languages', 'identifiers', 'author_sort', 'sort', 'series_index'}


def datatype(api, field):
    return 'comments' if field == 'comments' else api.field_metadata[field]['datatype']


def readonly_reason(api, field):
    if not field or field not in api.fields or field not in api.field_metadata:
        return tr('This is a read-only or calculated field and cannot be edited from the cloud.')
    kind = datatype(api, field)
    if kind not in {'text', 'series', 'rating', 'datetime', 'int', 'float', 'bool', 'enumeration', 'comments'}:
        return tr('This field type does not support direct editing.')
    if not field.startswith('#') and field not in WRITABLE:
        return tr('This is a system or read-only field and cannot be edited from the cloud.')
    return ''


@dataclass
class Change:
    field: str
    term: str
    before: dict
    after: dict
    indices: dict
    value: object


def prepare(api, field, term, book_ids, value=None, remove=False):
    reason = readonly_reason(api, field)
    if reason:
        raise ValueError(reason)
    if remove and field == 'title':
        raise ValueError(tr('A title cannot be cleared. Use Edit title instead.'))
    ids = set(book_ids)
    if not ids or not ids <= api.all_book_ids():
        raise ValueError(tr('The matching books changed. Refresh the cloud.'))
    kind = datatype(api, field)
    before = deepcopy(api.all_field_for(field, ids))
    if any(term not in field_terms(old, kind) for old in before.values()):
        raise ValueError(tr('Field contents changed. Refresh the cloud before continuing.'))
    if kind == 'comments' and not remove and len(set(before.values())) > 1:
        raise ValueError(tr('This summary represents different full comments. Edit individually to avoid overwriting different originals.'))
    if not remove:
        if kind in {'text', 'series', 'enumeration', 'comments'}:
            value = str(value).strip()
            if not value:
                raise ValueError(tr('The new value cannot be empty. Use Remove to clear it.'))
        if getattr(api.fields[field], 'is_many', False) and str(value).casefold() == term.casefold() and value != term:
            raise ValueError(tr("Changing only case can affect shared values outside this scope. Use calibre's native category manager."))
        if kind == 'series' and re.search(r'\[\s*-?\d+(?:\.\d+)?\s*\]\s*$', value):
            raise ValueError(tr('Enter only the series name, without a trailing [index]. Existing indices are preserved.'))
        if kind == 'enumeration' and value not in api.field_metadata[field].get('display', {}).get('enum_values', []):
            raise ValueError(tr('Choose an existing allowed value for this field.'))
        if field == 'languages':
            value = canonicalize_lang(value)
            if not value:
                raise ValueError(tr('Enter a valid language code, for example eng, zho or jpn.'))
        if kind == 'bool' and type(value) is not bool:
            raise ValueError(tr('Choose Yes or No.'))
        if kind == 'datetime' and not isinstance(value, datetime):
            raise ValueError(tr('Choose a valid date.'))
        if kind in {'int', 'rating'} and type(value) is not int:
            raise ValueError(tr('Enter an integer.'))
        if kind in {'int', 'float', 'rating'} and (isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value)):
            raise ValueError(tr('Enter a valid number.'))
        if kind == 'rating' and not 0 <= value <= 10:
            raise ValueError(tr('Ratings must be between 0 and 5 stars.'))
    after = {}
    multiple = api.field_metadata[field].get('is_multiple')
    for book_id, old in before.items():
        if field == 'identifiers':
            key = term.split(':', 1)[0]
            new = dict(old)
            if remove:
                new.pop(key, None)
            else:
                new[key] = value
        elif multiple:
            new = [item for item in old if str(item) != term] if remove else [value if str(item) == term else item for item in old]
            new = list(dict.fromkeys(new))
            if field == 'authors' and not new:
                new = [_('Unknown')]
        else:
            new = None if remove else value
        after[book_id] = new
    indices = api.all_field_for(field + '_index', ids) if kind == 'series' else {}
    return Change(field, term, before, after, indices, value)


def apply(api, change):
    if not set(change.before) <= api.all_book_ids() or api.all_field_for(change.field, change.before) != change.before:
        raise ValueError(tr('Books or fields changed during confirmation. Nothing was written; refresh and try again.'))
    if change.indices and api.all_field_for(change.field + '_index', change.indices) != change.indices:
        raise ValueError(tr('Series indices changed during confirmation. Nothing was written.'))
    try:
        changed = api.set_field(change.field, change.after, allow_case_change=False)
        if change.indices:
            indices = {book_id: 1.0 if change.after[book_id] is None else index
                       for book_id, index in change.indices.items()}
            changed |= api.set_field(change.field + '_index', indices)
        return changed
    except Exception as error:
        try:
            api.set_field(change.field, change.before, allow_case_change=False)
            if change.indices:
                api.set_field(change.field + '_index', change.indices)
        except Exception as rollback_error:
            raise RuntimeError(tr('Writing and rollback both failed. Check affected books. Write: {value0}; rollback: {value1}').format(value0=error, value1=rollback_error)) from error
        raise RuntimeError(tr('Writing failed; original values restored: {value0}').format(value0=error)) from error
