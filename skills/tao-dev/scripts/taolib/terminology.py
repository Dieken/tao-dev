"""Opt-in literal glossary checks; do not infer word senses or translate terms."""
import re
from collections import defaultdict

from markdown_it.rules_inline import backtick, image, link
from tao_messages import Message

from .model import Diagnostic

RULE = 'TAO-TERM-001'
MYST_TARGET = re.compile(r'\([^\s()]+\)=')
_HTML_EXCLUSION = re.compile(r'<(/?)(a|blockquote|cite|code|kbd|pre|q|samp|script|style)(?=[\s/>])', re.IGNORECASE)


def track_source_breaks(md):
    """Keep line counts that Markdown discards when normalizing spans."""
    def mapped(rule):
        def parse(state, silent):
            start, before = state.pos, len(state.tokens)
            matched = rule(state, silent)
            if not silent and len(state.tokens) > before:
                # A link's closing token accounts for its label and destination;
                # the prose walker skips the intervening tokens.
                state.tokens[-1].meta['source_breaks'] = state.src.count('\n', start, state.pos)
            return matched
        return parse

    for name, rule in (('backticks', backtick), ('link', link), ('image', image)):
        md.inline.ruler.at(name, mapped(rule))


def _inline_prose(parts, line):
    text = []
    hidden = []
    linked = False
    for part in parts:
        kind = part.type
        if kind == 'link_close':
            linked = False
        elif linked:
            continue
        elif kind == 'link_open':
            linked = True
        elif kind == 'text':
            if not hidden:
                text.append(part.content)
            continue
        elif kind in ('em_open', 'em_close', 'strong_open', 'strong_close'):
            continue

        if text:
            yield line, ''.join(text)
            text.clear()
        if kind in ('softbreak', 'hardbreak'):
            line += 1
        elif kind == 'html_inline':
            line += part.content.count('\n')
            tag = _HTML_EXCLUSION.match(part.content)
            if tag and not part.content.endswith('/>'):
                name = tag[2].lower()
                if not tag[1]:
                    hidden.append(name)
                elif hidden and hidden[-1] == name:
                    hidden.pop()
        else:
            line += part.meta.get('source_breaks', 0)
    if text:
        yield line, ''.join(text)


def prose_blocks(tokens, offset):
    """Yield mapped inline text outside quotes, code and citations."""
    quotes = 0
    row = None
    for token in tokens:
        if token.type == 'blockquote_open':
            quotes += 1
        elif token.type == 'blockquote_close':
            quotes -= 1
        elif token.type == 'tr_open':
            row = token.map
        elif token.type == 'tr_close':
            row = None
        if quotes or token.type != 'inline' or not (location := token.map or row):
            continue
        line = offset + location[0] + 1
        blocks = _inline_prose(token.children or (), line)
        if ')=' not in token.content:
            yield from blocks
            continue
        # CommonMark can group a MyST target and its following prose into one
        # paragraph. Check the source line, not its rendered or escaped text.
        targets = {n for n, source in enumerate(token.content.split('\n'), line)
                   if MYST_TARGET.fullmatch(source.strip())}
        yield from ((n, text) for n, text in blocks if n not in targets)


# Han characters can touch either another Han phrase or a Latin word in prose.
_HAN = ('\u3007\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff'
        '\U00020000-\U0002ee5f\U0002f800-\U0002fa1f\U00030000-\U0003347f')
_WORD_CHAR = rf'[^\W{_HAN}]'


def _alternatives(words):
    patterns = []
    for word in sorted(words, key=lambda word: (-len(word), word)):
        start = rf'(?<!{_WORD_CHAR})' if re.fullmatch(_WORD_CHAR, word[0]) else ''
        end = rf'(?!{_WORD_CHAR})' if re.fullmatch(_WORD_CHAR, word[-1]) else ''
        patterns.append(start + re.escape(word) + end)
    return '|'.join(patterns)


def matchers(documents):
    candidates = defaultdict(lambda: defaultdict(dict))
    excluded = defaultdict(set)
    preferred_words = defaultdict(set)
    for doc in documents:
        locale = (doc.metadata.get('locale') or '').casefold()
        if not locale:
            continue
        for term in doc.terms:
            preferred = term['preferred']
            preferred_words[locale].add(preferred.casefold())
            for avoid in term['avoid']:
                key = avoid.strip().casefold()
                if 'scope' in term:
                    excluded[locale].add(key)
                else:
                    candidates[locale][key].setdefault(preferred, (doc.path, term['line']))
    for locale, words in candidates.items():
        unique = {word: next(iter(targets.items())) for word, targets in words.items()
                  if len(targets) == 1 and word not in excluded[locale] and word not in preferred_words[locale]}
        if unique:
            avoided = re.compile(_alternatives(unique))
            protected = [word for word in preferred_words[locale] if avoided.search(word)]
            # Look ahead so overlapping preferred phrases both protect their full span.
            enclosing = re.compile(f'(?=({_alternatives(protected)}))') if protected else None
            yield locale, (avoided, enclosing, unique)


def check(result, blocks_by_path):
    rules = dict(matchers(result.documents.values()))
    for path, blocks in blocks_by_path.items():
        locale = (result.documents[path].metadata.get('locale') or '').casefold()
        if locale not in rules:
            continue
        pattern, enclosing, terms = rules[locale]
        reported = set()
        for line, text in blocks:
            text = text.casefold()
            spans = span = None
            protected_end = 0
            for match in pattern.finditer(text):
                if enclosing and spans is None:
                    spans = enclosing.finditer(text)
                    span = next(spans, None)
                while span is not None and span.start() <= match.start():
                    protected_end = max(protected_end, span.end(1))
                    span = next(spans, None)
                if match.end() <= protected_end:
                    continue
                word = match[0]
                if (line, word) in reported:
                    continue
                reported.add((line, word))
                preferred, (source, definition_line) = terms[word]
                result.diagnostics.append(Diagnostic(
                    RULE, 'warning', path, line,
                    Message('Glossary prefers {arg0} to {arg1}.', preferred, word),
                    'Use the preferred term if it matches the intended meaning.',
                    related_locations=[{'path': source, 'line': definition_line}]))
