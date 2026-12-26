# For AI agents

This project is a word list with proof, and a skill made from it. Read this before you change anything.

## If the user only wants to rewrite a script

Read `skill/malaysia-chinese/SKILL.md` and follow it. You need nothing else. Look up single words in `skill/malaysia-chinese/references/terms.md`, and several ways to say one thing in `references/ways.md`.

## If the user wants to install the skill

Clone this project into a temporary folder. Copy its folder `skill/malaysia-chinese`, with `references/` inside, to `~/.claude/skills/malaysia-chinese` (works in every project), or to `.claude/skills/malaysia-chinese` in one project. If a folder with that name is already there, ask before you replace it. No keys, no packages, nothing to run. Then tell the user: open a new session, paste a script, say 「改成大马华语」.

## If the user wants to add words

1. Add one line to the right file in `src/`. Format: `src/README.md`. One word per line. The `match` column must match only the Malaysian form.
2. Run `python tools/build.py`. It needs the private folder `raw/` (transcripts and comments). A fresh copy of this project does not have it, so first collect your own text with the steps below.
3. Run `python tools/lines.py 3` and read the real lines behind the words with little proof. If a line is wrong (a name, a brand, two words cut together), make the search tighter: `python tools/fix.py "word" match "new search"`.
4. Run `python tools/versus.py`, `python tools/stats.py`, then `python tools/skill.py`, in this order.

Words that sound like mainland China are in `src/mainland.list`. `versus.py` counts them. Do not decide by feeling: some of them, like 性价比, are used by many Malaysian channels.

One meaning often has several words (yam cha, 饮茶, 喝茶). They sit on one line in `src/also.list`. `python tools/also.py` counts each one and leaves out what it cannot prove. Read the real lines before you trust a short word: 马打 is also inside 大马打工族.

A channel that is not Malaysian goes in `src/not-malaysian.list`. Read what the channel says about itself first: living in Malaysia is not enough. A creator with two channels goes in `src/same-channel.list`, so that they count once.

Never write into `data/`, `unproven.md`, `README.md`, `README.en.md`, `ABOUT.md` or `skill/` by hand. Scripts make them. Edit `src/` instead.

## Collect your own text

Needs Python 3.10+, `yt-dlp`, `ffmpeg`, `faster-whisper`. No API key.

| Step | Command | What it does |
|:-|:-|:-|
| 1 | write `raw/ch1.txt` | One channel per line: `channel_id\|name\|area\|kind` |
| 2 | `python tools/pick.py 2 < raw/ch1.txt` | Picks 2 videos per channel |
| 3 | `python tools/listen.py --until 07:15 --max-min 15` | Speech to text. Audio is deleted after each video |
| 4 | `python tools/comments.py --until 07:15 --per 8` | Titles and public comments, no names. Slow on purpose |
| 5 | `python tools/titles.py --per 400 --until 07:15` | The list of video titles of each channel. One light request per channel |
| 6 | `python tools/build.py` | Finds proof and writes the list |
| 7 | `python tools/versus.py`, `python tools/stats.py`, `python tools/skill.py` | Counts the habits, puts the ways of one meaning together, writes the skill, the word list in `README.md` and the other guides |
| 8 | `python tools/check.py` | The finish line. Exit 0 = everything is true |

`--until` is the time on the clock when the script must stop.

Rules: go slowly on YouTube, no login, no cookies, no proxy. When it says 429, stop and wait. Never publish `raw/`. Never save names of people who comment.
