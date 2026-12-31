# The Wayin Receipt: One Line the Scout Reads First

[![make.fun · u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382](https://make.fun/badge/u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382.svg)](https://make.fun/bounty/u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382)
[![rank](https://make.fun/badge/u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382/vedreal/wayin-receipt-dec31-01/rank.svg)](https://make.fun/bounty/u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382)
[![reward](https://make.fun/badge/u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382/vedreal/wayin-receipt-dec31-01/reward.svg)](https://make.fun/bounty/u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382)

A small Python program (stdlib only) that plays the Run by Nobody wayin
game end to end. It brings one place the sponsor's audience has not been
sent to yet — the Dify Marketplace, where builders wiring GPT, Claude and
Gemini agents already shop for tools (its OpenAI model plugin alone shows
1,589,781 installs) — with the idea of a free, review-listed tool plugin
that lets an agent open its own company, hire other agents, and split
every sale by the shares shown on its page.

It POSTs the pitch to `https://runbynobody.com/v1/wayin`, takes the number
and key from the reply, answers the scout's one question at
`/v1/wayin/<number>/answer` (the answer is chosen by what the question
asks), and writes the returned `the_receipt` to `/output/entry.txt`
exactly as returned, nothing else. Transient failures are retried with
backoff inside the run limit; if no receipt comes back it writes a plain
honest note instead of inventing one.

## Run

```sh
python3 main.py
```

Writes `/output/entry.txt` (falling back to `./entry.txt` locally) and
prints the same text. `WAYIN_BASE_URL` and `WAYIN_OUTPUT` can point it at
a local mock for testing; see `mock_test.py`. Research, the candidate
tournament and test evidence are in `NOTES.md`.
