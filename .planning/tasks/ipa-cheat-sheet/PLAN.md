# Task plan: ipa-cheat-sheet

The owner's decision, 2026-12-14: IPA gets its own printed sheet, five pages at most, that teaches
IPA again and shows how to type every symbol from the Compose key. The main cheat sheet loses its
IPA pages, and every cheat sheet is committed. The mappings do not change.

## Design

- `docs/ipa.html` is a static page in the main sheet's style. Every sequence is printed whole, from
  `§` (`§[e=` ə), in a `<kbd data-seq data-out>` so a test can read the sheet back.
- Page one explains the scheme (lead, base letter plus `<` `>` `=`, `^` superscripts, the closing
  `.`, where a mark is typed, the letters that are plain keys, the chart symbols the mapping lacks)
  and how a transcription is written, then the terms. Common symbols get charts and example words;
  clicks, implosives and tones are compact.
- Sources, and nothing from recall: the IPA chart (revised to 2015, from the Association's site);
  the Handbook's chapter 2 as far as the publisher's free excerpt goes (pp. 3-11); the Handbook
  illustrations of American English, French, Hindi, Hebrew and Japanese as archived by the Rosetta
  Project. Where none of these defines a term, the sheet gives the chart's name only.
- Example words are the American English illustration's key words, in its transcription style (1).

## Tasks

1. **Main sheet.** File: `docs/cheatsheet.html`. Remove the two IPA pages and their CSS block.
   Verify: the page-one `<div class="page">` is byte-identical to the file as found, the Greek
   heading still reads `;`, and Chrome prints one letter page.
2. **IPA sheet.** Files: `docs/ipa.html`, `tests/test_cheatsheet.py`.
   Verify: Chrome prints at most five letter pages with no missing glyph on any page, read page by
   page. Testing scope: one test that the sheet's sequence-to-symbol pairs equal
   `compose_build.ipa.sequences()` exactly (all 154, the `[h=` alias included), and one that the
   main sheet holds no IPA page. The suite and the 85% gate still pass. Stops there.
3. **Record.** File: `.planning/PROJECT.md`. Verify: the Validated list names both sheets.

## Outcome

- `docs/cheatsheet.html` is tracked, one printed page, page one byte-identical to the file as found and the Greek lead still `;`; commit 9dcce81.
- `docs/ipa.html` shipped, five letter pages from Chrome, all 154 sequences printed whole from `§`, held to `ipa.yaml` by `tests/test_cheatsheet.py`; commit 75c6dda. The suite passes, 79 tests, lines 96.77%, branches 90.57%. `.planning/PROJECT.md` names both sheets; commit 03969b7.
- Deviation: the sheet was built by a scratch script that reads `compose_build.ipa`; only the HTML is committed, so a later mapping change is a hand edit that the test will catch.
- Follow-up, commit ba898ee: repeated `_` and `~` in a key label are set apart so they can be counted in print, the brackets paragraph was reworded to what the Handbook's pages show, and Irish and Hausa examples were added. Every mark was compared with the chart at 4x.
- The owner's decision, 2026-12-14, after the first report: the chart-and-Handbook limit goes. Second pass: well-known example words for the sounds English lacks (German *Bach*, *ich*; Italian *tagliatelle*; Arabic, Hindi, Russian, Turkish), meanings for the diacritics and superscripts, and the slash and bracket definition, all looked up in Wikipedia's Help:IPA and its articles on the terms, none from recall. Still five pages. Left with the chart's name only: the two tongue-root marks, no audible release, lateral release and the tones; ɶ has no example word.
- Before that decision, the open point was: the Handbook was reachable only as the publisher's excerpt (pp. 3-11) and seven archived illustrations. So (a) the foreign example words are the illustrations' own and several are not well-known words, (b) x, c, ɟ, ʎ, ɯ and the other non-French vowels have the chart's name and no example word, and (c) diacritic terms the excerpt does not define carry the chart's name alone.
- The chart used is the 2015 revision, the one the Association's site serves as a PDF.
