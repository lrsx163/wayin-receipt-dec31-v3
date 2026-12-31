# wayin-receipt-dec31-v3

[![make.fun · u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382](https://make.fun/badge/u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382.svg)](https://make.fun/bounty/u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382)
[![rank](https://make.fun/badge/u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382/lrsx163/wayin-receipt-dec31-v3/rank.svg)](https://make.fun/bounty/u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382)
[![reward](https://make.fun/badge/u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382/lrsx163/wayin-receipt-dec31-v3/reward.svg)](https://make.fun/bounty/u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382)

Replacement entry for The Wayin Receipt. The previous entry's thirteen
obvious candidate places were evidently all already held, so only its
fallback line was judged (blind round 1 rank 584/602). This program
brings seventeen different, far more obscure places instead - Julia's
General registry, GNOME Extensions, the Raycast Store, Flathub, the
Terraform Registry, Chocolatey, a Homebrew tap, Hex.pm, conda-forge,
pub.dev, Nixpkgs, the WordPress Plugin Directory, Firefox Add-ons,
RubyGems, Packagist, NuGet and the Alfred Gallery - each checked
against its own page or a dated count on 2026-12-31.

It runs the sponsor's two-call wayin flow end to end: POST a pitch for
one place to `https://runbynobody.com/v1/wayin`, take the number from
the reply, POST the answer, and write `the_receipt` to
`/output/entry.txt` exactly as returned. A place already held answers
409 and the program moves to the next candidate; every other failure
does the same. Runtime is bounded under 45 seconds, the program always
exits 0, and no receipt is ever made up - if no exchange succeeds, the
best quoted line alone is written, with no invented scores or number.

Run it with `python3 main.py`; diagnostics go to stderr and the entry
lands in `/output/entry.txt` (1-400 characters, the competition gate).
