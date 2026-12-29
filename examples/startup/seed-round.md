# A seed round with two closings

An invented company raises $1,500,000 on SAFEs under Rule 506(b), the exemption for rounds that are not offered to the public. Nobody
is hiding anything, and each closing looks small. The plan is in [seed-round.json](seed-round.json):

| Day | What happens | Buyers who are not accredited |
| --- | --- | --- |
| January 11, 2027 | Family and friends sign | 22 |
| January 26, 2027 | Form D goes to the SEC, on its last day | |
| March 22, 2027 | Former colleagues sign | 15 |

```bash
.lake/build/bin/eagle path private_round examples/startup/seed-round.json
```
```text
BREACH on 2027-03-22: the company must stay at 35 buyers without accreditation in any 90 days
instead: “Former colleagues sign SAFEs, 15 of them not accredited” would break no such rule from April 11, 2027 on, if nothing else changes
```

**The trap.** Many people remember “35 per round”. Rule 506(b)(2)(i) counts something else: the buyers who are not accredited “in
offerings under this section in any 90-calendar-day period”. Between January 11 and March 22 there are 37. The exemption is then gone
for the round and not only for the last two buyers, and Rule 508 does not forgive this slip: it names the limit of 35 as significant to
the offering as a whole. (What is left is section 4(a)(2) of the Securities Act itself, which has no fixed number and is much harder
to rely on. Eagle does not work it out.)

The count is of a window in time, so two things follow that are not obvious. A quiet round that stays open for months can take more
than 35 such buyers in all. And calling the second closing another round does not help, because the window looks across rounds.

With the second closing on April 12 the plan keeps every rule that Eagle has here ([seed-round-later.json](seed-round-later.json)):

```bash
.lake/build/bin/eagle path private_round examples/startup/seed-round-later.json
```
```text
KEEPS  the plan breaks none of these duties, on the facts given.
```

**What about a post on X?** Suppose a founder posts about the round between the closings, and the post counts as an offer to the
public. With even one buyer who is not accredited, no exemption under Rule 506 is left:

```bash
.lake/build/bin/eagle ask private_round public_offer=yes demo_day=no unaccredited=22 exempt_round
```
```text
SETTLED exempt_round: the round is not exempt from registration under Rule 506.
```

Not covered here: State notice filings, what a disclosure document for buyers without accreditation must contain, and whether a given
message counts as an offer to the public. This is information and not legal advice.
