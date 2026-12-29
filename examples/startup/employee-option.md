# One option, from the offer letter to the sale

An engineer joins an invented Delaware startup. The offer letter promises options on 200,000 shares. Seven questions come up over six
years, and each one has a date in it that somebody could miss.

## 1. The offer letter is not a grant

```bash
.lake/build/bin/eagle ask de_equity_grant "thing=an option or a warrant" "approved_by=nobody yet: it is only in an offer letter or an email" valid
```
```text
SETTLED valid: the grant is not valid yet.
```

Only a resolution of the board (or somebody to whom the board gave a limited power) can grant an option: 8 Del. C. § 157.

## 2. Four of five signatures

On February 10, 2027 the board consent goes around by email. Four of the five directors sign. The fifth signs on February 24.

```bash
.lake/build/bin/eagle ask de_consent directors=5 directors_signed=4 board_forbidden=no board_decided
```
```text
SETTLED board_decided: the board has not decided.
```

Without a meeting, the board needs all its members: 8 Del. C. § 141(f). So the option is not granted on February 10.

## 3. The two weeks cost the valuation

The price of $2.00 comes from an independent valuation as of February 20, 2026. On February 10 it would still have been fresh:

```bash
.lake/build/bin/eagle ask option_price "method=an independent appraisal" valued_on=2026-02-20 option_granted_on=2027-02-10 big_news=no presumed_right
```
```text
SETTLED presumed_right: the value is presumed to be right.
```

On February 24 it is older than twelve months:

```bash
.lake/build/bin/eagle ask option_price "method=an independent appraisal" valued_on=2026-02-20 option_granted_on=2027-02-24 big_news=no presumed_right
```
```text
SETTLED presumed_right: the value is not presumed to be right.
```

If the price turns out to be too low, it is the engineer and not the company who pays the additional tax of 20 percent (26 U.S.C.
§ 409A). The board does it again: a new valuation gives $2.20, and on March 22, 2027 all five directors sign a grant at $2.20.

## 4. Part of the option is not an ISO

50,000 shares open up each year, worth $110,000 at the value of the grant. Only $100,000 a year can be an incentive stock option:

```bash
.lake/build/bin/eagle ask iso called_iso=yes is_employee=yes plan_approved=yes plan_date=2026-01-12 granted_on=2027-03-22 term_years=10 price=2.20 value_at_grant=2.20 not_transferable=yes voting_share=1 family_votes=0 this_value=110000 earlier_value=0 iso_part other_part
```
```text
SETTLED iso_part: the value of the shares that open up this year as incentive stock options is $100,000.
SETTLED other_part: the value of the shares that open up this year as nonstatutory options is $10,000.
```

## 5. Leaving

The engineer leaves on June 28, 2030.

```bash
.lake/build/bin/eagle ask iso left_on=2030-06-28 disabled=no latest_exercise
```
```text
SETTLED latest_exercise: the last day for an exercise that keeps the benefit after leaving is September 28, 2030.
```

The plan of the company may set an earlier day: many say 90 days, which here is September 26.

## 6. The sale

On September 26, 2030 the engineer exercises the incentive stock options on 100,000 shares and pays $220,000. The shares are worth
$1,000,000 that day. In 2031 a buyer offers $1,500,000 for them. On June 30:

```bash
.lake/build/bin/eagle ask iso called_iso=yes is_employee=yes plan_approved=yes plan_date=2026-01-12 granted_on=2027-03-22 term_years=10 price=2.20 value_at_grant=2.20 not_transferable=yes voting_share=1 family_votes=0 still_employed=no left_on=2030-06-28 disabled=no exercised_on=2030-09-26 paid_for_shares=220000 value_at_exercise=1000000 sale_price=1500000 arms_length=yes sold_iso_on=2031-06-30 wage_income
```
```text
SETTLED wage_income: the part taxed like wages is $780,000.
```

On September 27, a day more than a year after the exercise:

```bash
.lake/build/bin/eagle ask iso called_iso=yes is_employee=yes plan_approved=yes plan_date=2026-01-12 granted_on=2027-03-22 term_years=10 price=2.20 value_at_grant=2.20 not_transferable=yes voting_share=1 family_votes=0 still_employed=no left_on=2030-06-28 disabled=no exercised_on=2030-09-26 paid_for_shares=220000 value_at_exercise=1000000 sale_price=1500000 arms_length=yes sold_iso_on=2031-09-27 wage_income
```
```text
SETTLED wage_income: the part taxed like wages is $0.
```

What is not taxed like wages is still taxed as a capital gain. And the exercise itself can bring alternative minimum tax in 2030 on
the $780,000, which Eagle does not work out: ask before exercising.

## 7. QSBS counts from the exercise, not from the grant

The company was small enough for qualified small business stock when the shares were issued. The option was granted in 2027, but the
shares were acquired in 2030, so in 2031 nothing of the gain is free of tax:

```bash
.lake/build/bin/eagle ask qsbs is_corporation=no original=yes acquired=2030-09-26 gain=1280000 cost=220000 used_before=0 used_same_year=0 limit_was_reached=no files_separately=no c_corporation=yes gross_assets=40000000 active_share=90 idle_property=no bought_back_own=no buyback_share=0 "field=software, hardware, biotech, manufacturing, retail or another field that the law does not exclude" sold=2031-09-27 tax_free
```
```text
SETTLED tax_free: the gain that is free of federal income tax is $0.
```

After three years from the exercise it would be half:

```bash
.lake/build/bin/eagle ask qsbs is_corporation=no original=yes acquired=2030-09-26 gain=1280000 cost=220000 used_before=0 used_same_year=0 limit_was_reached=no files_separately=no c_corporation=yes gross_assets=40000000 active_share=90 idle_property=no bought_back_own=no buyback_share=0 "field=software, hardware, biotech, manufacturing, retail or another field that the law does not exclude" sold=2033-09-26 tax_free
```
```text
SETTLED tax_free: the gain that is free of federal income tax is $640,000.
```

This follows the texts in `sources/` as they stood in December 2026. It is information and not legal or tax advice.
