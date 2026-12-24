import random

from hiredesk.search import Index, tokenise

WORDS = "hammer drill bit breaker mixer cement tower ladder sander floor edge generator petrol diesel pump hose trench plate roller saw tile cutter".split()


def test_tokenise():
    assert tokenise("Floor-sander, 230V (8 inch)") == ["floor", "sander", "230v", "8", "inch"]


def test_whole_words_come_before_beginnings():
    index = Index()
    index.add(1, "Drilling rig")
    index.add(2, "Drill")
    assert index.query("drill") == [2, 1]


def test_every_word_must_match():
    index = Index()
    index.add(1, "Floor sander")
    index.add(2, "Edge sander")
    assert index.query("sander floor") == [1]
    assert index.query("sander pump") == []
    assert index.query("") == []


def test_adding_again_replaces():
    index = Index()
    index.add(1, "Pump")
    index.add(1, "Hose")
    assert index.query("pump") == []
    assert index.query("hose") == [1]
    assert len(index) == 1


def test_against_a_plain_scan():
    rng = random.Random(7)
    docs = {n: " ".join(rng.choice(WORDS) for _ in range(rng.randrange(1, 6))) for n in range(400)}
    index = Index()
    for key, text in docs.items():
        index.add(key, text)
    for key in rng.sample(sorted(docs), 100):
        index.remove(key)
        del docs[key]
    for _ in range(3000):
        query = [w[: rng.randrange(2, len(w) + 1)] for w in rng.sample(WORDS, rng.randrange(1, 3))]
        want = {k for k, text in docs.items() if all(any(w.startswith(q) for w in text.split()) for q in query)}
        assert set(index.query(" ".join(query), limit=len(docs))) == want
