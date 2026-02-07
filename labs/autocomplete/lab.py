"""
6.101 Lab:
Autocomplete
"""

# NO ADDITIONAL IMPORTS!

# import string # optional import
# import pprint # optional import
# import typing # optional import
import doctest
import string
from typing import Any, Self, Generator

from text_tokenize import tokenize_sentences


class PrefixTree:
    """
    Stores a condensed mapping from word strings to values.
    """

    def __init__(self):
        self.value = None
        self.children = {}

    def __setitem__(self,
            word: str,
            value: Any
    ) -> None:
        """
        Mutates the tree so that the word is associated with the given value.
        Raises a TypeError if the given word is not a string.
        """
        if type(word) != str:
            raise TypeError('word must be a string')
        if word == '':
            self.value = value
        else:
            first = word[0]
            if first not in self.children:
                self.children[first] = PrefixTree()
            self.children[first].__setitem__(word[1:], value)

    def __getitem__(self,
            word:str
    ) -> Any:
        """
        Returns the value for the specified word.
        Raises a KeyError if the given word is not in the tree.
        Raises a TypeError if the given word is not a string.
        """
        node = self.find_prefix_subtree(word)
        if node is None or node.value is None:
            raise KeyError("word not found")
        return node.value

    def __contains__(self,
            word:str
    ) -> bool:
        """
        Returns a boolean indicating whether the given word has a set value in the tree.
        Raises a TypeError if the given key is not a string.
        """
        node = self.find_prefix_subtree(word)
        return node is not None and node.value is not None

    def __iter__(self):
        """
        Generator that yields tuples of all the (word, value) pairs in the tree.
        """
        def generator(tree, word):
            if tree.value is not None:
                yield word, tree.value
            for k, v in tree.children.items():
                yield from generator(v, word + k)
        yield from generator(self, '')

    def __delitem__(self,
            word: str
    ) -> None:
        """
        Deletes the value of the given word from the tree.
        Raises a KeyError if the given word does not exist.
        Raises a TypeError if the given word is not a string.
        """
        node = self.find_prefix_subtree(word)
        if node is None or  node.value is None:
            raise KeyError("word not found")
        node.value = None

    def find_prefix_subtree(self,
            word:str
    ) -> Self:
        if type(word) != str:
            raise TypeError('word must be a string')
        if word == '':
            return self
        first = word[0]
        if first not in self.children:
            return None
        return self.children[first].find_prefix_subtree(word[1:])


def word_frequencies(
        text: str
) -> PrefixTree:
    """
    Given a piece of text as a single string, creates and returns a prefix tree whose
    keys are the words that appear in the text, and whose values are the number of times
    the associated word appears in the text.
    """
    result = PrefixTree()
    for sentence in tokenize_sentences(text):
        for word in sentence.split():
            if word not in result:
                result[word] = 1
            else:
                subtree = result.find_prefix_subtree(word)
                subtree.value += 1
    return result


def autocomplete(
        tree: PrefixTree,
        prefix: str,
        max_count: int=None
) -> set[str]:
    """
    Returns the set of the most-frequently occurring words that start with the given
    prefix string in the given tree. Includes only the top max_count most common words
    if max_count is specified, otherwise returns all auto-completions.
    """
    subtree = tree.find_prefix_subtree(prefix)

    if subtree is None:
        return set()
    result = [prefix + k for k, v in sorted(subtree, key=lambda t: t[1], reverse=True)]

    return set(result) if max_count is None else set(result[:max_count])


def generate_edits(
        word: str
) -> Generator[str, None, None]:
    """
    Generate all the possible ways to edit the given word string consisting
    entirely of lowercase letters in the range from "a" to "z".

    An edit for a word can be any one of the following:
    * A single insertion (add a single letter from "a" to "z" anywhere in the word)
    * A single deletion  (remove any one character from the word)
    * A single replacement (replace any one character in the word with a character in
      the range "a" to "z")
    * A two-character transpose (switch the positions of any two adjacent characters)

    Finding all valid edits may result in outputting duplicate edits or the
    original word. This function must be a generator function!
    """
    letters = string.ascii_lowercase
    n = len(word)

    # Deletions: remove one character
    for i in range(n):
        yield word[:i] + word[i+1:]

    # Transposes: swap two adjacent characters
    for i in range(n - 1):
        yield word[:i] + word[i+1] + word[i] + word[i+2:]

    # Replacements: replace each character with a–z
    for i in range(n):
        for ch in letters:
            yield word[:i] + ch + word[i+1:]

    # Insertions: insert a–z at every position (including before and after)
    for i in range(n + 1):
        for ch in letters:
            yield word[:i] + ch + word[i:]


def autocorrect(
        tree: PrefixTree,
        prefix: str,
        max_count: int=None
) -> set[str]:
    """
    Returns the set of words that represent valid ways to autocorrect the given prefix
    string. Starts by including auto-completions. If there are fewer than max_count
    auto-completions (or if max_count is not specified), then includes the
    most-frequently occurring words that differ from prefix by a small edit, up to
    max_count total elements (or all elements if max_count is not specified).
    """
    autocompletions = list(autocomplete(tree, prefix, max_count))
    if max_count is not None and max_count <= len(autocompletions):
        return set(autocompletions[:max_count])

    valid_edits = [edit for edit in generate_edits(prefix) if edit in tree]
    valid_edits.sort(key= lambda edit: tree[edit], reverse=True)

    results = set(autocompletions)
    if max_count is not None:
        for edit in valid_edits:
            results.add(edit)
            if len(results) >= max_count:
                break
        return results
    else:
        results.update(valid_edits)
        return results


def word_filter(tree: PrefixTree, pattern: str) -> set[str]:
    """
    Returns a set of all words in the given tree that match the pattern string.
    Each character in the pattern is one of:
        - '*' : matches any sequence of zero or more characters,
        - '?' : matches any single character,
        - otherwise: must match the same character in the word.
    """
    if pattern == '':
        # If we consumed the whole pattern, the word matches only if this node stores a word
        return {''} if tree.value is not None else set()

    ch = pattern[0]

    # Case 1: single-character wildcard '?'
    if ch == '?':
        results = set()
        for letter, subtree in tree.children.items():
            for rest in word_filter(subtree, pattern[1:]):
                results.add(letter + rest)
        return results

    # Case 2: multi-character wildcard '*'
    elif ch == '*':
        results = set()

        # Option 1: '*' matches zero characters → skip the '*'
        results.update(word_filter(tree, pattern[1:]))

        # Option 2: '*' matches one or more characters → try each child
        for letter, subtree in tree.children.items():
            for rest in word_filter(subtree, pattern):
                results.add(letter + rest)

        return results

    # Case 3: literal letter
    else:
        if ch not in tree.children:
            return set()
        results = set()
        for rest in word_filter(tree.children[ch], pattern[1:]):
            results.add(ch + rest)
        return results



if __name__ == "__main__":
    _doctest_flags = doctest.NORMALIZE_WHITESPACE | doctest.ELLIPSIS
    doctest.testmod(optionflags=_doctest_flags)  # runs ALL doctests
    # doctest.run_docstring_examples( # runs doctests for one function
    #    PrefixTree.__getitem__,
    #    globals(),
    #    optionflags=_doctest_flags,
    #    verbose=True
    # )

    text = """Python is fun to learn.
    It is powerful and versatile.
    You can build almost anything with it!"""

    tree = word_frequencies("1 man mat mattress map me met a man a a a map man met")
    print(word_filter(tree, 'mattress'))