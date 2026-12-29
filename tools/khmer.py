"""Puts ICU's list of Khmer words inside the program, for finding where words begin.

    python3 tools/khmer.py khmerdict.txt     writes layout/khmer_data.blood

The list is icu4c/source/data/brkitr/dictionaries/khmerdict.txt of github.com/unicode-org/icu; its
license is in assets/khmer-words-license.txt. Each letter is kept as one byte, in the same order:
U+1780 is %, and those that would be a backslash or come after it are one further on.
"""
import os, sys

# Words the list lacks.
MORE = ['ឦសាន្ត']

words = set(MORE)
for line in open(sys.argv[1], encoding='utf-8-sig'):
    w = line.strip().split('\t')[0]
    if w and all('\u1780' <= c <= '\u17d3' for c in w): words.add(w)

# The commonest words, counted in Khmer Wikipedia articles: these are guessed first.
common = [w.strip() for w in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'khmer-common.txt'), encoding='utf-8') if w.strip() in words]

def byte(c):
    b = ord(c) - 0x1780 + 0x25
    return chr(b + (b >= 0x5c))

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
with open(os.path.join(root, 'layout', 'khmer_data.blood'), 'w') as f:
    f.write('/// Made by tools/khmer.py from the ICU project\'s Khmer dictionary; change that instead of this file.\n')
    f.write('/// Copyright (C) 2016 and later: Unicode, Inc. and others. License: assets/khmer-words-license.txt\n')
    f.write('/// Copyright (c) 2011-2015 International Business Machines Corporation and others. All Rights Reserved.\n')
    f.write('namespace layout\n\n/// Every word in order, one a line, a byte for each letter.\n')
    f.write('const KHMER_WORDS: str = "\n' + '\n'.join(sorted(''.join(map(byte, w)) for w in words)) + '\n"\n')
    f.write('\n/// The commonest of them, in the same way.\n')
    f.write('const KHMER_COMMON: str = "\n' + '\n'.join(sorted(''.join(map(byte, w)) for w in common)) + '\n"\n')
print(len(words), 'words')
