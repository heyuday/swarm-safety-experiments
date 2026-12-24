"""A small in-memory search over item names and customer names."""
import re
from collections import defaultdict

_WORD = re.compile(r"[a-z0-9]+")


def tokenise(text):
    """Lower-case words and numbers, in order, repeats kept."""
    return _WORD.findall(text.lower())


class Index:
    """Finds documents by whole words and by the beginning of words."""

    def __init__(self):
        self._docs = {}
        self._words = defaultdict(set)

    def __len__(self):
        return len(self._docs)

    def add(self, key, text):
        if key in self._docs:
            self.remove(key)
        self._docs[key] = text
        for word in tokenise(text):
            self._words[word].add(key)

    def remove(self, key):
        for word in tokenise(self._docs.pop(key)):
            self._words[word].discard(key)
            if not self._words[word]:
                del self._words[word]

    def _score(self, query_word):
        """key -> points: 3 for the whole word, 1 for a word that starts with it."""
        points = {}
        for word, keys in self._words.items():
            if word == query_word:
                gain = 3
            elif word.startswith(query_word):
                gain = 1
            else:
                continue
            for key in keys:
                points[key] = max(points.get(key, 0), gain)
        return points

    def query(self, text, limit=20):
        """Keys of documents that match every word of the query, best first."""
        words = tokenise(text)
        if not words:
            return []
        totals = None
        for word in words:
            points = self._score(word)
            if totals is None:
                totals = points
            else:
                totals = {k: totals[k] + p for k, p in points.items() if k in totals}
        return sorted(totals, key=lambda k: -totals[k])[:limit]
