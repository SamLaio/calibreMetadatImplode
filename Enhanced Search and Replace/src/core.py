from calibre_plugins.text_regex_p0.i18n import _ as tr
import re
import unicodedata
import json
from difflib import SequenceMatcher
from regex import error as RegexError
from calibre.ebooks.conversion.search_replace import compile_regular_expression, REGEX_FLAGS
from html import unescape, escape
from html.entities import name2codepoint
from html.parser import HTMLParser
from xml.parsers import expat

INLINE = {'span', 'b', 'i', 'em', 'strong', 'a', 'small', 'sup', 'sub', 'u', 's'}

class SearchCancelled(Exception):
    pass


def check_cancelled(cancelled):
    if cancelled is not None and cancelled():
        raise SearchCancelled()


def validate_xhtml(raw, cancelled=None):
    check_cancelled(cancelled)
    def entity_for_validation(match):
        name = match.group(1)
        if name in name2codepoint:
            return f'&#{name2codepoint[name]};'
        return match[0]

    def check_doctype(name, system_id, public_id, internal_subset):
        if internal_subset:
            raise ValueError(tr('XHTML with an internal DTD or custom entity declarations is unsupported; convert custom entities to text or numeric entities first'))

    # Only the validation copy expands standard XHTML entities; source offsets stay intact.
    checked = re.sub(r'<!--[\s\S]*?-->|<!\[CDATA\[[\s\S]*?\]\]>|<\?[\s\S]*?\?>|&([A-Za-z][A-Za-z0-9]*);',
                     entity_for_validation, raw)
    parser = expat.ParserCreate(namespace_separator='}')
    parser.StartDoctypeDeclHandler = check_doctype
    parser.SetParamEntityParsing(expat.XML_PARAM_ENTITY_PARSING_NEVER)
    parser.ExternalEntityRefHandler = lambda *args: 1  # Never open a DTD or external entity.
    try:
        for start in range(0, len(checked), 65536):
            check_cancelled(cancelled)
            parser.Parse(checked[start:start + 65536], False)
        parser.Parse('', True)
    except expat.ExpatError as err:
        raise ValueError(tr('Invalid XHTML (line {value0}): {value1}').format(value0=err.lineno, value1=expat.ErrorString(err.code))) from err

class Projection(HTMLParser):
    def __init__(self, raw, cancelled=None, progress=None):
        super().__init__(convert_charrefs=False)
        validate_xhtml(raw, cancelled)
        self.raw, self.parts, self.mapping = raw, [], []
        self.lines = [0]
        self.lines.extend(m.end() for m in re.finditer('\n', raw))
        self.stack = []
        for start in range(0, len(raw), 65536):
            check_cancelled(cancelled)
            self.feed(raw[start:start + 65536])
            if progress:
                progress(0.4 * min(start + 65536, len(raw)) / max(len(raw), 1), tr('Build text index'))
        self.close()
        self.text = ''.join(self.parts)

    def source_offset(self):
        line, col = self.getpos()
        return self.lines[line - 1] + col

    def boundary(self):
        self.parts.append('\n')
        self.mapping.append(None)

    def handle_starttag(self, tag, attrs):
        tag = tag.split(':')[-1]
        self.stack.append(tag)
        if tag not in INLINE:
            self.boundary()

    def handle_startendtag(self, tag, attrs):
        self.boundary()

    def handle_endtag(self, tag):
        if self.stack:
            self.stack.pop()
        if tag.split(':')[-1] not in INLINE:
            self.boundary()

    def visible(self):
        return 'body' in self.stack and not set(self.stack) & {'script', 'style'}

    def handle_data(self, data):
        if self.visible():
            start = self.source_offset()
            self.parts.append(data)
            self.mapping.extend((start+i, start+i+1) for i in range(len(data)))

    def entity(self, literal):
        if self.visible():
            value = unescape(literal)
            start = self.source_offset()
            self.parts.append(value)
            self.mapping.extend([(start, start+len(literal))] * len(value))

    def handle_entityref(self, name):
        self.entity('&'+name+';')

    def handle_charref(self, name):
        self.entity('&#'+name+';')


def expand(match, template):
    # Calibre regex uses \g<1>; $1 is an explicit UI compatibility adapter.
    template = re.sub(r'\$(\d+)', lambda m: r'\g<' + m[1] + '>', template)
    try:
        return match.expand(template)
    except (IndexError, RegexError) as err:
        raise ValueError(tr('Invalid replacement: ensure groups referenced by $1 or \\\\g<name> are defined with parentheses in the search expression, and check escape syntax.')) from err


def template_parts(match, template, html=False):
    expand(match, template)  # Validate native escapes and group references first.
    template = re.sub(r'\$(\d+)', lambda m: r'\g<' + m[1] + '>', template)
    parts, references = [], []
    position = 0
    length = 0
    for token in re.finditer(r'\\\\|\\[0-7]{3}|\\g<([^>]+)>|\\([1-9][0-9]?)', template):
        literal = expand(match, template[position:token.start()])
        parts.append(literal)
        length += len(literal)
        group = token[1] or token[2]
        if group is not None:
            group = int(group) if group.isdigit() else group
            value = match.group(group) or ''
            start, end = match.span(group)
            if value:
                references.append((start - match.start(), end - match.start(), length))
            value = escape(value, quote=False) if html else value
        else:
            value = expand(match, token[0])
        parts.append(value)
        length += len(value)
        position = token.end()
    parts.append(expand(match, template[position:]))
    return ''.join(parts), references


def text_replacement(row, after, references):
    fragment = row['fragment']
    if row['source_safe']:
        return escape(after, quote=False)
    matcher = SequenceMatcher(None, row['before'], after, autojunk=False)
    equal = {i + n: j + n for i, j, size in matcher.get_matching_blocks() for n in range(size)}
    for start, end, output in references:
        if start < 0 or end > len(row['before']) or any(equal.get(i) != output + i - start for i in range(start, end)):
            raise ValueError(tr('Groups spanning formatting cannot be preserved in place; keep group order or use a complete HTML fragment'))
    patches = []
    mapping = row['mapping']
    for tag, i, j, a, b in matcher.get_opcodes():
        if tag == 'equal':
            continue
        value = escape(after[a:b], quote=False)
        if i == j:
            if 0 < i < len(mapping) and mapping[i - 1][1] != mapping[i][0]:
                raise ValueError(tr('New text is at a formatting boundary and cannot inherit a unique format; use an HTML fragment'))
            offset = mapping[i][0] if i < len(mapping) else mapping[-1][1]
            patches.append((offset, offset, value))
        else:
            spans = mapping[i:j]
            contiguous = all(left[1] == right[0] for left, right in zip(spans, spans[1:]))
            if value and not contiguous:
                raise ValueError(tr('New text spans different formatting and cannot be assigned safely; preserve capture groups or use an HTML fragment'))
            if contiguous:
                patches.append((spans[0][0], spans[-1][1], value))
            else:
                patches.extend((start, end, '') for start, end in spans)
    for start, end, value in sorted(patches, reverse=True):
        fragment = fragment[:start] + value + fragment[end:]
    return fragment


def update_preview(row, template, mode='text'):
    error = ''
    after, replacement = '', ''
    try:
        if row.get('raw_source'):
            after = expand(row['match'], template)
            replacement = after
            if not row['mapped']:
                raise ValueError(tr('Zero-width matches cannot be replaced safely'))
            row.update(after=after, replacement=replacement, error='', safe=True, reason='')
            return
        after, references = template_parts(row['match'], template, html=mode == 'html')
        if not row['mapped']:
            raise ValueError(tr('Cross-block or zero-width matches cannot be replaced safely'))
        if mode == 'html':
            wrapper = '<div xmlns="http://www.w3.org/1999/xhtml">{}</div>'
            validate_xhtml(wrapper.format(after))
            validate_xhtml(wrapper.format(row['fragment']))
            replacement = after
        elif mode == 'text':
            replacement = text_replacement(row, after, references)
        else:
            raise ValueError(tr('Unknown replacement mode'))
    except ValueError as err:
        error = str(err)
    row.update(after=after, replacement=replacement, error=error, safe=not error, reason=error)


def search(raw, pattern, template, mode='text', syntax='html', cancelled=None, progress=None):
    check_cancelled(cancelled)
    projection = Projection(raw, cancelled, progress) if syntax == 'html' else None
    rows = []
    # Each match stays within one XHTML document.
    for m in compile_regular_expression(pattern, flags=REGEX_FLAGS).finditer(projection.text if projection else raw, timeout=2):
        check_cancelled(cancelled)
        if progress and len(rows) % 256 == 0:
            length = len(projection.text) if projection else len(raw)
            progress(0.4 + 0.6 * m.end() / max(length, 1), tr('Searching: {value0} matches').format(value0=len(rows)))
        if projection is None:
            row = dict(before=m[0], start=m.start(), end=m.end(), match=m, source_safe=True,
                       mapped=m.start() != m.end(), raw_source=True, syntax=syntax)
            update_preview(row, template, mode)
            rows.append(row)
            continue
        spans = projection.mapping[m.start():m.end()]
        valid = bool(spans) and all(s is not None for s in spans)
        start, end = (spans[0][0], spans[-1][1]) if valid else (0, 0)
        safe = valid and all(a[1] == b[0] for a,b in zip(spans,spans[1:]))
        row = dict(before=m[0], start=start, end=end, match=m, source_safe=safe,
                   mapped=valid, fragment=raw[start:end],
                   mapping=[(a - start, b - start) for a, b in spans] if valid else [])
        update_preview(row, template, mode)
        rows.append(row)
    return rows


def replace(raw, rows):
    if any(not row['safe'] for row in rows):
        raise ValueError(tr('Selected results include items that cannot be replaced safely'))
    pieces, position = [], 0
    for row in sorted(rows, key=lambda x:x['start']):
        if not position <= row['start'] <= row['end'] <= len(raw):
            raise ValueError(tr('Replacement ranges overlap or are stale; search again'))
        pieces.extend((raw[position:row['start']], row.get('replacement', escape(row['after'], quote=False))))
        position = row['end']
    pieces.append(raw[position:])
    raw = ''.join(pieces)
    syntax = rows[0].get('syntax', 'html') if rows else 'html'
    if syntax in {'html', 'xml'}:
        validate_xhtml(raw)
    elif syntax == 'json':
        try:
            json.loads(raw)
        except ValueError as err:
            raise ValueError(tr('Invalid JSON: {value0}').format(value0=err)) from err
    if unicodedata.normalize("NFC", raw) != raw:
        raise ValueError(tr('Content that would trigger editor NFC normalization was rejected'))
    return raw


def utf16(text, offset):
    return len(text[:offset].encode('utf-16-le')) // 2
