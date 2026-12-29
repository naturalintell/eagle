# What is in the corpus

3,157,900 programs for 3,212,155 sections in force: 25,006,825 rules and 6,361,475 links. Every program compiles.
The other 54,255 sections have their words here and no program: most hold only a heading, a date or a note, and in a few Eagle finds no rule.

`scripts/get_corpus.sh` downloads federal law and 27 of the states: Alabama, Alaska, California, Connecticut, Delaware, Florida, Illinois, Iowa, Kentucky, Maine, Minnesota, Missouri,
Montana, Nevada, North Carolina, North Dakota, Oregon, South Carolina, South Dakota, Texas, Utah, Vermont, Virginia, Washington, West Virginia, Wisconsin and Wyoming. Not in the
download: the other 23 states and the District of Columbia, the regulations of Maine and Texas, the constitution of Texas, most of California's regulations, and the official words of the sections. Most
links from state law to federal law are read from those words, so a corpus without them has few of these links. Eagle's replies say so.

## Federal law

| | Sections in force | Rules |
| --- | ---: | ---: |
| Code of Federal Regulations | 224,063 | 1,676,618 |
| Constitution | 71 | 202 |
| Agency guidance in the Federal Register | 1,352 | 27,209 |
| Public laws outside the Code | 34,514 | 119,101 |
| Orders and proclamations of the President | 2,769 | 30,841 |
| Holdings of the Supreme Court | 1,155 | 2,260 |
| United States Code | 51,006 | 479,617 |

## The States

Sections in force, and the day of the text. Two years stand for a body of law whose parts have different days. `eagle read … --text` prints the day of a section. An empty field: that
body of law is not in the corpus. Where no day stands, the source gives none.

| | Statutes | | Constitution | | Regulations | |
| --- | ---: | --- | ---: | --- | ---: | --- |
| Alabama | 44,875 |  | 1,149 |  | 15,289 |  |
| Alaska | 18,102 |  | 214 |  | 14,792 |  |
| Arizona | 25,103 | Nov 10, 2026 | 324 | Oct 30, 2026 | 11,289 | 2003 to 2025 |
| Arkansas | 35,793 | Jul 1, 2024 | 515 | Dec 5, 2024 | 30,434 | Nov 30, 2026 |
| California | 161,181 |  | 382 |  | 7,100 | Dec 28, 2026 |
| Colorado | 31,989 | Oct 2, 2026 | 366 | Oct 2, 2026 | 49,937 | Dec 1, 2026 |
| Connecticut | 25,903 |  | 110 |  | 14,283 |  |
| Delaware | 21,833 |  | 202 |  | 10,388 |  |
| District of Columbia | 18,586 | Dec 16, 2026 | 82 | Dec 16, 2026 | 21,291 | Nov 30, 2026 |
| Florida | 24,993 |  | 213 |  | 14,033 |  |
| Georgia | 28,315 | Dec 31, 2025 | 289 | Dec 31, 2025 | 12,685 | Dec 1, 2026 |
| Hawaii | 21,600 | Jan 6, 2026 | 170 | Jan 6, 2026 | 14,994 | 1983 to 2025 |
| Idaho | 22,697 | Jul 1, 2026 | 234 | Jul 1, 2026 | 8,453 | Jul 1, 2026 |
| Illinois | 65,886 |  | 148 |  | 48,324 |  |
| Indiana | 75,954 | Jul 1, 2026 | 180 | Nov 3, 2026 | 25,007 | Dec 28, 2026 |
| Iowa | 25,998 |  | 181 |  | 17,108 |  |
| Kansas | 29,423 | Jul 1, 2025 | 166 | Jul 1, 2026 | 9,404 | Dec 1, 2026 |
| Kentucky | 25,030 |  | 245 |  | 4,046 |  |
| Louisiana | 43,325 | Nov 10, 2026 | 356 | Oct 29, 2026 | 26,526 | 2014 to 2026 |
| Maine | 25,421 |  | 153 |  | 19,854 | Apr 4, 2025 |
| Maryland | 39,485 | Nov 3, 2026 | 300 | Oct 30, 2026 | 29,014 | Dec 1, 2026 |
| Massachusetts | 24,583 | 2026 | 185 | Oct 15, 2026 | 19,636 | 2006 to 2025 |
| Michigan | 40,394 | Dec 17, 2026 | 280 | Dec 17, 2026 | 16,178 | Nov 30, 2026 |
| Minnesota | 27,967 |  | 136 |  | 15,647 |  |
| Mississippi | 27,721 | Jul 1, 2024 | 276 | Dec 5, 2024 | 32,971 | Nov 30, 2026 |
| Missouri | 30,277 |  | 408 |  | 5,921 |  |
| Montana | 30,282 |  | 168 |  | 13,786 |  |
| Nebraska | 36,528 | Dec 28, 2026 | 202 | Dec 28, 2026 | 12,930 | 1993 to 2026 |
| Nevada | 49,069 |  | 208 |  | 30,734 |  |
| New Hampshire | 26,585 | 2024 to 2026 | 145 | 2025 to 2026 | 37,029 | 2009 to 2026 |
| New Jersey | 56,243 | Oct 25, 2026 | 73 | Nov 2, 2021 | 14,255 | 2017 to 2026 |
| New Mexico | 27,260 | Nov 30, 2026 | 265 | Nov 30, 2026 | 42,842 | Nov 30, 2026 |
| New York | 39,747 | 2025 to 2026 | 202 | Jun 5, 2026 | 7,825 | 2021 to 2026 |
| North Carolina | 28,381 |  | 154 |  | 20,679 |  |
| North Dakota | 25,179 |  | 191 |  | 11,478 |  |
| Ohio | 33,786 | 2025 to 2026 | 248 | 2023 to 2026 | 19,395 | 2014 to 2026 |
| Oklahoma | 33,073 | 2025 to 2026 | 404 | Dec 22, 2019 | 12,097 | 2017 to 2026 |
| Oregon | 39,218 |  | 337 |  | 40,821 |  |
| Pennsylvania | 46,418 | Nov 10, 2026 | 237 | Mar 7, 2022 | 36,842 | Sep 5, 2026 |
| Rhode Island | 32,200 | Nov 2, 2026 | 119 | Dec 28, 2026 | 11,623 | Jan 4, 2022 |
| South Carolina | 30,655 |  | 224 |  | 5,783 |  |
| South Dakota | 39,949 |  | 260 |  | 19,433 |  |
| Tennessee | 33,530 | Jul 1, 2024 | 150 | Nov 8, 2022 | 13,496 | 1999 to 2025 |
| Texas | 122,523 |  | 409 |  | 5,107 | 2019 to 2026 |
| Utah | 27,359 |  | 187 |  | 19,654 |  |
| Vermont | 23,222 |  | 98 |  | 1,056 |  |
| Virginia | 31,388 |  | 131 |  | 22,429 |  |
| Washington | 51,858 |  | 271 |  | 53,112 |  |
| West Virginia | 26,175 |  | 215 |  | 15,382 |  |
| Wisconsin | 18,178 |  | 147 |  | 19,676 |  |
| Wyoming | 16,506 |  | 310 |  | 14,792 |  |

Gaps, and texts older than the rest:

| | |
| --- | --- |
| Alaska | Regulations: 9% of the sections have their rules here and not their words |
| Arkansas | Constitution: before the amendments approved in November 2026. Regulations: 8 of 1,123 parts are missing |
| California | Regulations: titles 8 and 18, and parts of titles 1, 2, 3 and 10 |
| Delaware | Regulations: 35% of the sections have their rules here and not their words |
| District of Columbia | Regulations: all titles but 2 and 13 |
| Hawaii | Regulations: 731 of 962 chapters |
| Illinois | Statutes: three quarters of the sections are compared with the text on the State's own site; among the rest, a few dozen may be cut short. Constitution: 3% of the sections have their rules here and not their words |
| Iowa | Constitution: 8% of the sections have their rules here and not their words |
| Maine | Regulations: rules changed since April 2025 stand as they were then; 64 files could not be read |
| Massachusetts | Regulations: 474 of 4,261 rules are missing, among them the building code |
| Mississippi | Statutes: some 500 sections that name a day of their own repeal are kept as in force |
| Missouri | Regulations: 36% of the sections have their rules here and not their words |
| Nebraska | Regulations: one chapter is missing |
| New Jersey | Regulations: from the agencies' own chapters and archived pages, most of 2019 to 2026 |
| New Mexico | Regulations: 19.27.28 is missing |
| New York | Regulations: Health, and parts of the other titles |
| North Carolina | Regulations: 8% of the sections have their rules here and not their words |
| North Dakota | Constitution: 6% of the sections have their rules here and not their words |
| Oklahoma | Regulations: 40 titles; without Human Services and Taxation, and with a part of Health |
| Rhode Island | Regulations: five parts are missing |
| South Carolina | Constitution: 4% of the sections have their rules here and not their words |
| South Dakota | Regulations: 11% of the sections have their rules here and not their words |
| Tennessee | Constitution: before the amendments approved in November 2026. Regulations: each chapter as last archived; a quarter of the rules stand as before 2010 |
| Texas | Regulations: parts of titles 1, 16, 19, 22, 28 and 40 |
| Vermont | Regulations: 57% of the sections have their rules here and not their words |
| Washington | Regulations: 3% of the sections have their rules here and not their words. Constitution: 4% of the sections have their rules here and not their words |
| West Virginia | Regulations: 96% of the sections have their rules here and not their words |
| Wisconsin | Regulations: 108 rules have only their heading |
