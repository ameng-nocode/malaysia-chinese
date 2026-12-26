# Malaysia Chinese (大马华语)

A library of how Malaysians really speak Chinese, and a skill that rewrites any Chinese script so it sounds Malaysian.

[中文和完整词库](README.md)

AI writes Chinese like mainland China or Taiwan. A Malaysian hears it in one second: 空调, 堵车, 小伙伴, 绝绝子. This project fixes that with real proof, not guesses. Some words surprised us: we thought Malaysians never say 性价比, but about 10 Malaysian channels use it themselves, so the skill does not call it wrong.

## What is inside

| File | What |
|:-|:-|
| [`README.md`](README.md#词库), [`data/words.json`](data/words.json) | The simple list: how China says it, all the ways Malaysia says it |
| [`skill/malaysia-chinese/`](skill/malaysia-chinese/SKILL.md) | The skill. Give it a script, get Malaysian Chinese back, in 3 levels |
| [`skill/malaysia-chinese/references/terms.md`](skill/malaysia-chinese/references/terms.md) | The full word list, easy to read, with a link to where each word was found |
| [`data/terms.json`](data/terms.json), [`data/terms.csv`](data/terms.csv) | The same list as data. Open the CSV in Excel or Google Sheets |
| [`data/also.json`](data/also.json) | One meaning, several ways to say it (yam cha, 饮茶, 喝茶), with the number of channels for each |
| [`data/habits.json`](data/habits.json) | How often real speakers use 啦, 咯, 讲 or 说, English words |
| [`unproven.md`](unproven.md) | Words we believe but could not prove yet. Help wanted |

## The numbers

| | |
|:-|:-|
| Verified words and patterns | **611** (102 of them are English words people mix in) |
| Found in 5 or more channels | 419 |
| Heard in real speech (not only read) | 372 |
| Used by 2 or more channels in their own speech or titles | 460 |
| Found only in comments so far (weaker proof) | 67 |
| Malaysian channels used | 59 |
| Videos listened to | 77 videos from 49 channels, 15.2 hours |
| Public comments read | 30,990 |

## Before and after

| Mainland style | Malaysian |
|:-|:-|
| 今天堵车，我晚点到。 | 今天塞车，我迟点到。 |
| 这款空调性价比超高，安装师傅半小时就搞定。 | 这架冷气很值得，师傅半个小时就 settle。 |
| 你什么时候下班？一起去吃夜宵吧。 | 你几时放工？一起去吃宵夜啦。 |

## Use the skill

**Claude Code:** say this, it installs the skill for you:

```
Set up this skill for me: https://github.com/ameng-nocode/malaysia-chinese
```

By hand: download this project, then copy the folder `skill/malaysia-chinese` into `.claude/skills/` in your project (or `~/.claude/skills/` for all projects). Then say: "改成大马华语" or "make this script sound Malaysian".

**ChatGPT, Gemini or any other AI:** open [`SKILL.md`](skill/malaysia-chinese/SKILL.md), copy everything into the chat or the custom instructions, then paste your script. For more words, add `references/terms.md` as a file.

**Three levels**

| Level | For | Particles (啦, 咯) |
|:-|:-|:-|
| 1 light | company pages, courses, quotations | none |
| 2 normal | short videos, posts, voice-over | a few |
| 3 heavy | comedy, chat between friends | more, never every line |

## How a word gets in

1. We listen to public videos from Malaysian channels on our own PC (speech to text), and read titles and public comments.
2. A script searches for each word in that real text. The search matches only the Malaysian form, not the mainland form.
3. A word is **verified** only when it is found in **at least 2 different channels**. If not, it goes to `unproven.md`.
4. Almost every word has a link to the video. A few have none, because the comment behind them is sensitive. When it was heard, the link opens at that second.

The transcripts and comments are not in this project, because they belong to the people who made them. We publish only the word, our own meaning, our own example and the link.

## Test

25 scripts written in a strong mainland China style: ads, customer notices, a scam warning, comedy, news. A new AI rewrote them with only the skill. A different AI judged them: are the facts the same, do Malaysians really use these words, does it read well aloud.

- 15 of them were never used while we wrote the skill. 14 of those passed the first time.
- The one that failed was a gym ad. 办卡 and 月卡 (mainland gym sales words) were left in, with no warning. We fixed the rule, a new AI did it again, and it passed.
- The other 10 were used to find and fix problems in the rules, so passing them proves less.
- **The judge is an AI, not a person.** If a line sounds odd to you, please tell us.

Originals: [`tests/originals.md`](tests/originals.md). Rewrites: [`tests/rewrites.md`](tests/rewrites.md). Results: [`tests/result.json`](tests/result.json).

## Be honest: what is weak

- Speech to text makes mistakes with Malay, Hokkien and Cantonese words. Many of those words are proven by comments, not by sound. The list says which: 听 = heard in speech, 题 = in a video title, 留 = in a public comment. A comment can come from anyone in any country, so it is weaker proof.
- 2 channels is a low bar. Look at the 频道 number: more channels = more common.
- Many words are shared with Singapore, Hong Kong, Taiwan or south China. This list shows what Malaysians use. It does not say only Malaysians use it.
- The region column (north, central, south, east) is our own judgement, not measured.
- Most channels are from the Klang Valley, Penang and Johor. Sabah and Sarawak are thin.
- Rude words are marked `rude`. Racial insults are left out on purpose.

## Add words

Add one line to a file in `src/`. The format is in [`src/README.md`](src/README.md). A word needs proof from 2 Malaysian channels: send the video links with your pull request.

To run the whole thing yourself you need Python 3.10+, `yt-dlp`, `ffmpeg` and `faster-whisper`. Steps are in [`AGENTS.md`](AGENTS.md).

## License

[MIT](LICENSE) for the code, the word list and the skill.

Not affiliated with YouTube, Anthropic, OpenAI, Google or any brand or channel named in the list.
