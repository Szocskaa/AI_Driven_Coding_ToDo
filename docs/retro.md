# Retrospective

What worked, what did not, and what we would do in a next version.

## What worked

**Flors**
- Claude Code worked well. It helped me a lot to build everything and to understand the code.

**Áron**
- *(to be added by Áron)*

## What did not work so well

**Flors**
- Claude Code was not very creative when we needed new ideas.
- Understanding the code was sometimes hard.
- I needed my teammate's API key to use the AI features. That was inconvenient.

**Áron**
- *(to be added by Áron)*

**What the project history shows**
- We broke our own review rule: none of the pull requests #1 to #11 has a recorded review on GitHub, and some of the first stories were merged without a pull request (see `docs/decisions.md`).
- All automated tests passed, but voice input did not work on a fresh install. The tests used a fake speech model, so they did not notice that a new version of a library (`av`) had broken it. We only found this in the final test from a clean download.

## Next version

**Flors**
- I would look for a way to use the AI features without my teammate's API key.

**Áron**
- *(to be added by Áron)*

**Still in the backlog:** tags (F10), automatic tags (A5), "What should I do now?" (A8) and shared todos (F13). One idea for the API key is already in `docs/architecture.md`: a language model that runs on our own computers. It is free, but needs a big download and a strong laptop.
