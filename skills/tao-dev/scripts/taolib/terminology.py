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


def matchers(documents):
    candidates = defaultdict(lambda: defaultdict(dict))
    excluded = defaultdict(set)
    for doc in documents:
        locale = (doc.metadata.get('locale') or '').casefold()
        if not locale:
            continue
        for term in doc.terms:
            preferred = term['preferred']
            excluded[locale].add(preferred.casefold())
            for avoid in term['avoid']:
                key = avoid.strip().casefold()
                if 'scope' in term:
                    excluded[locale].add(key)
                else:
                    candidates[locale][key].setdefault(preferred, (doc.path, term['line']))
    for locale, words in candidates.items():
        unique = {word: next(iter(targets.items())) for word, targets in words.items()
                  if len(targets) == 1 and word not in excluded[locale]}
        if unique:
            alternatives = []
            for word in sorted(unique, key=lambda word: (-len(word), word)):
                # Han phrases need no whitespace. Keep boundaries for Latin
                # words, including those used in a Chinese glossary.
                start = r'(?<!\w)' if word[0].isascii() and word[0].isalnum() else ''
                end = r'(?!\w)' if word[-1].isascii() and word[-1].isalnum() else ''
                alternatives.append(start + re.escape(word) + end)
            yield locale, (re.compile('|'.join(alternatives)), unique)

def check(result, blocks_by_path):
    rules = dict(matchers(result.documents.values()))
    for path, blocks in blocks_by_path.items():
        locale = (result.documents[path].metadata.get('locale') or '').casefold()
        if locale not in rules:
            continue
        pattern, terms = rules[locale]
        reported = set()
        for line, text in blocks:
            for match in pattern.finditer(text.casefold()):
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
