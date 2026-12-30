# Redline

A word processor for Linux on Wayland, written in [Blood](https://github.com/anomalyco/blood). It opens and saves Word files.

**This is an early alpha.** Keep copies of documents that matter.

![Redline showing what changed since an earlier version](assets/screenshot.png)

## What it does

- Opens and saves `.docx`, and opens `.doc`. Also works with OpenDocument, RTF, Markdown, HTML and LaTeX, and exports PDF
- Keeps earlier versions on a timeline, and takes back one paragraph or all of them
- Full Emacs keys with chords, if you want them (Settings > Shortcuts)
- Several cursors, snippets, folding headings, Markdown as you type, typewriter mode
- Khmer: splits lines between words, checks spelling and counts words
- Tracked changes, comments and comparing documents
- Dark pages, themes, and sharp text for screens that aren't very fine

## Install

On Arch, from the AUR:

    yay -S redline-bin

Or take `redline-0.0.2-alpha-x86_64-linux.tar.gz` from [Releases](https://github.com/qwlp/redline/releases), unpack it and run `bin/redline`.

It needs Wayland, a Vulkan driver, glibc 2.44 or newer, and a processor with AVX2 (most since 2013).

## Without a window

    redline convert report.docx report.pdf

## Build

You need Blood v0.0.25, clang, and [wgpu-native](https://github.com/gfx-rs/wgpu-native) v29 in `~/.local/wgpu-native` with a `bin/wgpu-clang` that calls clang with its headers and library. Then:

    bin/install

It builds Redline and installs it for you only, in `~/.local`. Run `blood test` for the tests.

## Licence

MIT, see [LICENSE](LICENSE). `kit/ui` is Blood's window toolkit (MIT), the icons are from [Phosphor](https://phosphoricons.com) (MIT), and the Khmer word list comes from Unicode ([its licence](assets/khmer-words-license.txt)).
