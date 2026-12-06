WORD_SEPARATORS = (
    " \t\n\r\v\f\x1c\x1d\x1e\x1f"
    "\x85\xa0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006"
    "\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000"
)


def count_words(text):
    word_count = 0
    inside_word = False

    for character in text:
        if character in WORD_SEPARATORS:
            inside_word = False
        elif not inside_word:
            word_count += 1
            inside_word = True

    return word_count


def count_characters(text):
    return len(text)
