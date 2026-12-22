# Compose

A Compose key for macOS. Press `§`, type a short sequence, and a symbol, accented letter or emoji appears:

| Type | Get | | Type | Get |
|---|---|---|---|---|
| `§tm` | ™ | | `§'e` | é |
| `§->` | → | | `§"u` | ü |
| `§-m` | — | | `§~n` | ñ |
| `§12` | ½ | | `§vv` | ǚ |
| `§=E` | € | | `§;a` | α |
| `§+-` | ± | | `§[e=` | ə |
| `§inf` | ∞ | | `§lol` | 😂 |

To print `§` itself, type `§` twice.

The sequences live in plain YAML files. A small Python build turns them into `~/Library/KeyBindings/DefaultKeyBinding.dict`, the key-binding file macOS reads on its own, so nothing runs in the background.

## What you need

- macOS
- Python 3.12 or later
- A key that types `§`

I remap the non-US backslash key, aka `KC_NUBS` in QMK, to `§` using [Karabiner-Elements](https://karabiner-elements.pqrs.org/). It's triggered differently depending on the [keyboard I'm using](https://github.com/ohshitgorillas/qmk_userspace), but mostly by double-tapping the Fn key.

## Install

Clone the repository, then install the package in editable mode. The build finds the repository through the installed source, so a plain `pip install .` will not work.

```sh
python -m pip install -e .
```

Build the dict and put it live:

```sh
python -m compose_build.install mappings.yaml accents.yaml pinyin.yaml ipa.yaml cyrillic.yaml
```

This builds `build/DefaultKeyBinding.dict`, saves your current live dict to `~/Library/KeyBindings/backups/` if you have one, and then replaces it. Quit and reopen each app to see the change.

To go back to the newest backup:

```sh
python -m compose_build.restore
```

To build without touching the live dict:

```sh
python -m compose_build mappings.yaml accents.yaml pinyin.yaml ipa.yaml cyrillic.yaml
```

The output goes to `build/DefaultKeyBinding.dict`, or to the path you give with `-o`. The build refuses to write inside `~/Library/KeyBindings`; only the install does that.

## The sequences

Three printable cheat sheets list everything:

- [`docs/cheatsheet.html`](docs/cheatsheet.html): one page with everything except IPA and emojis.
- [`docs/ipa.html`](docs/ipa.html): five pages for the International Phonetic Alphabet, including instructions and examples.
- [`docs/emoji.html`](docs/emoji.html): one page with the emojis. It is generated from `mappings.yaml`, so run `python -m compose_build.emoji` after you change an emoji.

In short:

| Group | How it works | Examples |
|---|---|---|
| Accents | The mark, then the letter | `'e` é, `` `e `` è, `^o` ô, `"u` ü, `~n` ñ, `,c` ç, `vs` š, `,a` ą, `.z` ż, `=o` ő, `ou` ů |
| Pinyin tones | `_` `'` `v` `` ` `` then the vowel, with `v` for ü | `_a` ā, `'a` á, `va` ǎ, `` `a `` à, `vv` ǚ |
| Greek | `;` then a letter | `;a` α, `;D` Δ, `;p` π |
| Cyrillic | `]` then a letter, `y` and a vowel, or `=` and a letter | `]d` д, `]ya` я, `]yy` ы, `]=z` ж, `]=i` і |
| IPA | `[` then the keystrokes of [SIL's IPA keyboard](https://help.keyman.com/keyboard/sil_ipa) | `[e=` ə, `[s=` ʃ, `[n>` ŋ |
| Punctuation | | `-n` –, `-m` —, `<<` «, `..` …, `??` ¿, `<"` “, `>'` ’, `**` • |
| Math | | `^2` ², `_<` ≤, `/=` ≠, `sqrt` √, `int` ∫, `min` −, `=>` ⇒, `all` ∀ |
| Fractions | Numerator, then denominator | `12` ½, `34` ¾, `23` ⅔ |
| Money | | `\|c` ¢, `-L` £, `=E` €, `=Y` ¥ |
| Keyboard symbols | | `cmd` ⌘, `opt` ⌥, `shift` ⇧, `bksp` ⌫, `tab` ⇥, `ret` ↩ |
| Other letters | | `ae` æ, `ss` ß, `th` þ, `/o` ø, `/l` ł, `.i` ı |
| Isotopes | | `4h` ⁴He, `8u` ²³⁸U, `6p` ²⁰⁶Pb, `7s` ¹⁴⁷Sm |
| Emoji | | `lol` 😂, `:)` 🙂, `fire` 🔥 |

The IPA layer differs from SIL's keyboard in two ways. A superscript takes `^` first (`[^h` ʰ), and a sequence that another one starts with ends in `.` (`[}.` ˈ beside `[}}` ˌ).

## Make it yours

Edit `mappings.yaml`. Each line is a sequence and the text it inserts:

```yaml
tm: ™
"12": "½"
lol: 😂
```

Then run the install again.

The files are layers. The first file on the command line is yours and wins every conflict. The later files are lower layers:

| File | Holds | Source |
|---|---|---|
| `mappings.yaml` | Symbols, Greek, emoji and everything else | Written by hand |
| `accents.yaml` | Accented letters for European languages | `python -m compose_build.accents` |
| `pinyin.yaml` | Pinyin tone letters | `python -m compose_build.pinyin` |
| `ipa.yaml` | The International Phonetic Alphabet | `python -m compose_build.ipa` |
| `cyrillic.yaml` | Russian and Ukrainian letters | Written by hand |

Don't edit the three generated files by hand. Change the table in the generator under `src/compose_build/` and run its command again. Leave a layer off the command line if you don't want it.

`attic.yaml` holds emoji whose names clash with another sequence. No build loads it. To restore one, copy its line into `mappings.yaml` under a name that does not clash, such as `"sun "` (sun, then space) beside `sunflower`.

## Why the build is strict

A `DefaultKeyBinding.dict` has no timeout: a sequence fires the moment it matches. If `mu` gave μ, then `mushroom` could never be typed. So no sequence may be the start of another, and the build holds every file to that:

- A duplicate or a shadowed sequence in your own file refuses the build, with the file and line of each problem. Nothing is written.
- A lower-layer sequence that conflicts with a higher layer is dropped, and the build prints which one and why.
- The same sequence with the same result in two lower layers is kept once and reported as a `merged duplicate`. The five files above print 16 such lines on every build. They are normal, and the build still succeeds.

The build also escapes the characters `^ ~ $ @ #` and `\` in a sequence. macOS reads the first five as modifier keys, which would otherwise stop sequences such as `§^2` and `§~n` from firing.

## Limits

- It works in apps that use the Cocoa text system, which is most Mac apps. JetBrains editors, Qt apps and others that handle keys themselves ignore the dict.
- Apps read the dict when they start, so a change shows only after you quit and reopen them.
- The Compose key is `§`. To use another, change `ROOT_KEY` in `src/compose_build/emit.py`.
