# Redline

An office suite for Linux on Wayland, written in [Blood](https://github.com/anomalyco/blood): documents, spreadsheets and presentations in the tabs of one window. It opens and saves Word, Excel and PowerPoint files.

**This is an early alpha.** Keep copies of documents that matter.

![Redline showing what changed since an earlier version](assets/screenshot.png)

## What it does

- Documents, spreadsheets and presentations side by side in tabs, with the same keys, ribbon and search. Cells, charts, tables, pictures and shapes can be copied from one kind to another
- Drag files onto the window to open each in a tab of its own
- Spreadsheets: `.xlsx` and `.csv`, 409 functions, charts, tables, filters, rules and lists
- Presentations: `.pptx`, layouts, shapes, tables, charts, notes and a full-screen show. What you don't change is saved exactly as it was
- Opens and saves `.docx`, and opens `.doc`. Also works with OpenDocument, RTF, Markdown, HTML and LaTeX, and exports PDF
- Keeps earlier versions of documents, spreadsheets and presentations on a timeline, and takes back one paragraph, some cells or all of it
- Full Emacs keys with chords, if you want them (Settings > Shortcuts)
- Several cursors, snippets, folding headings, Markdown as you type, typewriter mode
- Khmer: splits lines between words, checks spelling and counts words
- Tracked changes, comments and comparing documents
- Dark pages, themes, and sharp text for screens that aren't very fine

## Install

    curl -fsSL https://raw.githubusercontent.com/qwlp/redline/main/install.sh | sh

That downloads the newest version, checks it, and puts it in `~/.local/bin` and in your app launcher, without root. To also open Word files with it, end the line with `sh -s -- --default` instead of `sh`. `redline uninstall` takes it away again.

You can also take `redline-x86_64-linux` from [Releases](https://github.com/qwlp/redline/releases) yourself, make it executable, and run it where it is or with `install`.

It runs on Ubuntu 22.04, Debian 12, Fedora and anything newer (glibc 2.35), on x86-64 processors from about 2009 on. It needs a Wayland desktop and a Vulkan driver. American English spelling is built in; for other languages, install a Hunspell dictionary.

### Updates

An installed Redline looks on GitHub once a day for a new version, checks it, and uses it from the next start on. It needs `curl`, and sends nothing about you or your documents. Turn it off in Settings > General, or run `redline update` to look right away. A Redline from a package manager leaves updates to that.

## Without a window

    redline convert report.docx report.pdf
    redline convert talk.pptx talk.pdf

## Build

You need Blood v0.0.25, clang, and [wgpu-native](https://github.com/gfx-rs/wgpu-native) v29 in `~/.local/wgpu-native` with a `bin/wgpu-clang` that calls clang with its headers and library. Then:

    bin/install

It builds Redline and installs it for you only, in `~/.local`. Run `blood test` for the tests, and `bin/release` to build the one file for everyone else.

## Licence

MIT, see [LICENSE](LICENSE). `kit/ui` is Blood's window toolkit (MIT), the icons are Microsoft's [Fluent UI System Icons](https://github.com/microsoft/fluentui-system-icons) and a few from [Phosphor](https://phosphoricons.com) (both MIT), and the Khmer word list comes from Unicode ([its licence](assets/khmer-words-license.txt)). The English one is from [SCOWL](https://wordlist.aspell.net) ([its licence](assets/english-words-license.txt)). `redline licenses` prints them all.
