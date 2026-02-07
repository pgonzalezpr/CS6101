# 6.101 recitation: grammars

test_grammar_1 = {
    "SENTENCE": [["NOUN", "VERB"], ["NOUN", "never", "VERB"]],
    "NOUN": [["pigs"], ["professors"]],
    "VERB": [["fly"], ["think"]],
}

test_grammar_2 = {
    "START": [["N"], ["ADJ", "N"], ["ADJ", "ADJ", "N"]],
    "ADJ": [["quirky"], ["hungry"], ["N"]],
    "N": [["cat"], ["dog"]],
}

test_grammar_3 = {
    "GREETING": [["hi", "there"], ["hi", "NAME"]],
    "NAME": [["Cameron"], ["Dana"], ["Bob", "Ross"]],
}


def one_phrase(grammar, root):
    """
    Using production rules from the grammar, expand root into any single valid
    phrase: a space-separated string containing only literal words.
    """
    pass


def all_phrases(grammar, root):
    """
    Using production rules from grammar, expand root into all legal phrases.
    Each phrase is a space-separated string, and we should return a set of all valid phrases.
    """
    pass


def join(s, separator, t):
    """
    returns concatenation of strings s and t,
    putting separator between them only if both are nonempty

    >>> join("pigs", " ", "fly")
    "pigs fly"
    >>> join("", " ", "pigs")
    "pigs"
    """
    if not s:
        return t
    if not t:
        return s
    return s + separator + t


###############
# TESTING CODE
###############

def test_all_phrases_1():
    all_phrases(test_grammar_1, "pigs") == {"pigs"}


def test_all_phrases_2():
    expected = {"pigs", "professors"}
    assert (
        all_phrases(
            test_grammar_1,
            "NOUN",
        )
        == expected
    )


def test_all_phrases_3():
    result = all_phrases(test_grammar_1, "SENTENCE")
    expected = {
        "pigs fly",
        "pigs think",
        "professors fly",
        "professors think",
        "pigs never fly",
        "pigs never think",
        "professors never fly",
        "professors never think",
    }
    assert result == expected


def test_all_phrases_4():
    expected = {"hungry", "quirky", "cat", "dog"}
    assert all_phrases(test_grammar_2, "ADJ") == expected


def test_all_phrases_5():
    result = all_phrases(test_grammar_2, "START")
    expected = {
        "cat",
        "dog",
        "hungry cat",
        "hungry dog",
        "quirky cat",
        "quirky dog",
        "cat cat",
        "cat dog",
        "dog cat",
        "dog dog",
        "hungry hungry cat",
        "hungry hungry dog",
        "hungry quirky cat",
        "hungry quirky dog",
        "hungry cat cat",
        "hungry cat dog",
        "hungry dog cat",
        "hungry dog dog",
        "quirky hungry cat",
        "quirky hungry dog",
        "quirky quirky cat",
        "quirky quirky dog",
        "quirky cat cat",
        "quirky cat dog",
        "quirky dog cat",
        "quirky dog dog",
        "cat hungry cat",
        "cat hungry dog",
        "cat quirky cat",
        "cat quirky dog",
        "cat cat cat",
        "cat cat dog",
        "cat dog cat",
        "cat dog dog",
        "dog hungry cat",
        "dog hungry dog",
        "dog quirky cat",
        "dog quirky dog",
        "dog cat cat",
        "dog cat dog",
        "dog dog cat",
        "dog dog dog",
    }
    assert result == expected


def test_all_phrases_6():
    result = all_phrases(test_grammar_3, "GREETING")
    expected = {
        "hi there",
        "hi Cameron",
        "hi Dana",
        "hi Bob Ross",
    }
    assert result == expected

