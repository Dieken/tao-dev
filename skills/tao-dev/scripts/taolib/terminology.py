"""Opt-in literal glossary checks; do not infer word senses or translate terms."""
import re
from collections import defaultdict

from tao_messages import Message

from .model import Diagnostic

RULE = 'TAO-TERM-001'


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
        parts = token.children or []
        if any(part.type == 'html_inline' for part in parts):
            continue  # Raw inline HTML can wrap code or quotations.
        start = line = offset + location[0] + 1
        mapped = token.content.count('\n') == sum(
            part.type in ('softbreak', 'hardbreak') for part in parts)
        linked = False
        for part in parts:
            if part.type in ('softbreak', 'hardbreak'):
                line += 1
            elif part.type == 'link_open':
                linked = True
            elif part.type == 'link_close':
                linked = False
            elif part.type == 'text' and not linked:
                yield line if mapped else start, part.content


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
