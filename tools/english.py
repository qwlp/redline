"""Puts an English spelling dictionary inside the program, for systems without one of their own.

    python3 tools/english.py en_US.aff en_US.dic     writes proof/english_data.blood

The files are from Ubuntu's hunspell-en-us 2020.12.07-2, made from SCOWL; the license is in
assets/english-words-license.txt.
"""
import os, sys

def quoted(path):
    t = open(path, encoding='utf-8').read()
    return '"' + t.replace('\\', '\\\\').replace('"', '\\"').replace('$', '$$') + '"'

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
with open(os.path.join(root, 'proof', 'english_data.blood'), 'w', encoding='utf-8') as f:
    f.write("/// Made by tools/english.py from SCOWL's American English dictionary; change that instead of this file.\n")
    f.write('/// Copyright 2000-2011 by Kevin Atkinson and others. License: assets/english-words-license.txt\n')
    f.write('namespace proof\n\n/// How words may begin and end, in the Hunspell format.\n')
    f.write('pub const ENGLISH_AFF: str = ' + quoted(sys.argv[1]) + '\n')
    f.write('\n/// Every word, with what it may begin and end in.\n')
    f.write('pub const ENGLISH_DIC: str = ' + quoted(sys.argv[2]) + '\n')
