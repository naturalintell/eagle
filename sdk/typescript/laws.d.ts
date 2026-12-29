// The facts and conclusions of each law. Written by scripts/write_types.py; do not edit.

import type { Amount, DateText, Money, Verdict, YesNo } from "./index.js";

/** Reports of cash transactions (United States). Leave out what is not known; never guess. */
export interface CurrencyReportsFacts {
  /** Is the financial institution a casino or a card club (with gaming revenue of more than $1,000,000 a year)? */
  casino?: YesNo;
  /** What is the largest single cash transaction, at any branch: a deposit, a withdrawal, an exchange, or another payment or transfer in cash? (Notes and coins only, foreign ones at their dollar value; not the part paid by check or transfer.) */
  largest?: Money;
  /** How much cash was paid in by or for the same person in one business day? Take everybody in turn who brought cash or for whom it was brought: add up, over all branches and accounts, what this person brought for anybody and what others brought for this person, and give the highest sum, without taking off cash paid out. (Deposits at night, on a weekend or on a holiday count on the next business day. In a table: group once by customer and once by the person who brings the cash.) (Total within any 1 days in a row, which can touch 1 calendar months.) */
  day_in?: Money;
  /** How much cash was paid out to or for the same person in one business day? Take everybody in turn who took cash or for whom it was taken: add up, over all branches and accounts, what this person took for anybody and what others took for this person, and give the highest sum, without the cash paid in. (A withdrawal on a weekend counts on the day on which the bank posts it, usually the next business day.) (Total within any 1 days in a row, which can touch 1 calendar months.) */
  day_out?: Money;
  /** Does the institution, with all its branches, know that these transactions are by or for the same person? */
  known?: YesNo;
  /** Has a currency transaction report been filed? */
  filed?: YesNo;
  /** Does anybody arrange cash transactions in any way (their size, number, day, place or person) in order that no report has to be made, or try to or help with it? (It counts even if the sum is $10,000 or less. Small amounts for another reason, such as the takings of each day, do not.) */
  split?: YesNo;
  /** On what day did the cash change hands? (Cash paid in at night, on a weekend or on a holiday counts on the next business day: give that day.) */
  cash_day?: DateText;
}

export interface CurrencyReportsAnswers {
  /** the institution must report the transaction */
  file_report: Verdict;
  /** nobody may split up transactions to avoid a report */
  no_structuring: Verdict;
  /** the last day for the report */
  report_by: string;
}

/** The Family and Medical Leave Act: rights, powers and penalties (United States). Leave out what is not known; never guess. */
export interface FmlaFacts {
  /** Did the employer have 50 or more employees, anywhere, on each working day of at least 20 weeks of this calendar year or the last one? Part-timers and people on leave count. */
  fifty?: YesNo;
  /** Is the employer a government: federal, a State, a county, a city, or one of their agencies or public schools? */
  public_agency?: YesNo;
  /** How many people does the employer have within 75 miles of this person's workplace, part-timers included (for remote work: of the office from which they get their work)? */
  near_50?: Amount;
  /** On what day did this person start at the employer? If they left and came back, the earlier time counts too, unless the break lasted seven years or more: give a start that is earlier by that time. */
  hired_on?: DateText;
  /** On what day does the leave begin? */
  leave_from?: DateText;
  /** How many hours did this person really work for the employer in the 12 months before the leave? Overtime counts; vacation, holidays, sick days and earlier leave do not. */
  hours_worked?: Amount;
  /** What is the leave for? A new child: birth, adoption or foster placement, and care for the child. A serious illness needs hospital care or continuing treatment; a child is one under 18, or a grown one who cannot care for themselves because of a disability. The employee's own illness counts if it keeps them from doing the job; pregnancy and childbirth are such an illness while they do. Active duty: matters that arise because a family member is called to it. */
  why?: "a new child" | "a serious illness of the spouse, a child or a parent" | "a serious illness of the employee" | "the active duty of the spouse, a child or a parent" | "another reason";
  /** If the leave is for a new child: on what day was the child born or placed, or when is it expected? */
  child_came_on?: DateText;
  /** How many weeks of leave under this act did this person already take in these 12 months? (If some was taken in single days or hours, the law leave_left works out what is left.) In weeks. */
  used_weeks?: Amount;
  /** Did the employer ask for a certification by a doctor or another health care provider? */
  asks_note?: YesNo;
  /** If the employer asked for a certification: did it get a complete one within the time allowed (at least 15 days after it asked, longer if that was not practicable)? */
  note_given?: YesNo;
  /** Does the employer let the person take the leave, as far as the twelve weeks go? */
  leave_granted?: YesNo;
  /** Does the employer make the person use up paid vacation, sick or family leave during these weeks? */
  paid_first?: YesNo;
  /** Does the person come back to work at the end of the leave? */
  comes_back?: YesNo;
  /** Does the employer give the person the same job back, or one with equivalent pay, benefits and other terms? */
  restored?: YesNo;
  /** Would this person have lost the job even without the leave, for example in a layoff that would have included them? */
  gone_anyway?: YesNo;
  /** Is this person paid a salary, and among the highest paid 10 percent of all employees within 75 miles of the workplace? */
  top_tenth?: YesNo;
  /** Would giving the job back cause substantial and grievous economic injury to the operations of the employer? Inconvenience and ordinary cost are not enough. */
  grave_injury?: YesNo;
  /** Did the employer tell the person that it intends to refuse the job for this reason, as soon as it saw that the injury would occur? */
  warned?: YesNo;
  /** If the leave had begun when that notice came: did the person choose not to return to work then? (Answer yes if the notice came before the leave began.) */
  stayed_out?: YesNo;
  /** Is this person covered by a group health plan of the employer? */
  has_plan?: YesNo;
  /** During the leave, does the employer keep the health insurance at the same level and on the same terms as if the person were at work? */
  plan_kept?: YesNo;
  /** Did the person lose any benefit because of the leave that was earned before it began, such as saved vacation days? */
  benefits_cut?: YesNo;
  /** Apart from refusing the leave, the job or the insurance: did the employer discourage, restrain or punish the use of leave under this act, or an attempt to use it? */
  hinders?: YesNo;
  /** Did the employer dismiss this person or treat them worse because they opposed a practice that this act forbids, filed a charge, or gave information or testimony? */
  punishes?: YesNo;
  /** How much pay, benefits and other compensation did this person lose because of the violation? If none: the direct costs, such as paying somebody else for care, up to 12 weeks of pay. */
  lost_pay?: Money;
  /** How much interest has run on that sum at the prevailing rate? */
  interest?: Money;
  /** Did the employer prove to the court that it acted in good faith and had reasonable grounds to believe that it broke no rule, and did the court reduce the sum for that reason? */
  reduced?: YesNo;
  /** On what day did the last event happen that makes up the violation, for example the refusal or the dismissal? */
  last_event_on?: DateText;
  /** Did the employer know that the act forbids what it did, or show reckless disregard for whether it does? */
  willful?: YesNo;
  /** On what day is the lawsuit filed, or on what day would it be? */
  sued_on?: DateText;
  /** Has the Secretary of Labor already filed a complaint in court over this person's losses, which was not dismissed without prejudice on the Secretary's own motion? */
  secretary_sued?: YesNo;
}

export interface FmlaAnswers {
  /** the employer is an employer in the sense of the act */
  employer_means: boolean;
  /** the employee is an eligible employee */
  eligible_means: boolean;
  /** the employer can demand a doctor's certification */
  demand_note: boolean;
  /** the employee has a right to unpaid leave */
  unpaid_leave: Verdict;
  /** the employer may count paid leave toward these weeks */
  use_paid_leave: boolean;
  /** the employer is exempt from giving the job back */
  key_employee: boolean;
  /** the employee has a right to the same or an equivalent job */
  job_back: Verdict;
  /** the employee has a right to keep the health insurance during the leave */
  insurance_kept: Verdict;
  /** benefits earned before the leave stay the employee's */
  benefits_stay: boolean;
  /** the employer must not interfere with these rights */
  no_interference: Verdict;
  /** the employer must not punish anybody for standing up for these rights */
  no_retaliation: Verdict;
  /** the employer breaks section 2615 */
  violation: boolean;
  /** the employer owes damages */
  damages: boolean;
  /** the employer owes the same sum again as liquidated damages */
  doubled: boolean;
  /** the damages in all */
  sum_owed: number;
  /** the last day to sue */
  last_day_to_sue: string;
  /** the employee can sue in a federal or State court */
  lawsuit: boolean;
}

/** Family leave in weeks, days and hours: what is left of the twelve weeks (United States). Leave out what is not known; never guess. */
export interface LeaveLeftFacts {
  /** How many hours does this person work in a normal week (five days of eight hours: 40)? If it changes from week to week: the average of the last 12 months. In hours. */
  week_hours?: Amount;
  /** How many whole weeks were taken in the 12 months that count? (Counted backward: the 12 months before the day that you ask about. With the calendar year or another fixed year: since that year began. Forward: since the first leave of that year.) A week that was taken off completely is a whole week, even if a holiday fell into it: Monday to Friday of two weeks in a row are 2. */
  full_weeks?: Amount;
  /** How many hours were taken in the same 12 months beside those whole weeks, as single days or parts of a day (a day of eight hours: 8)? In such weeks holidays and days on which the company was closed do not count. In hours. */
  part_hours?: Amount;
  /** If the leave year is counted backward from each day of leave: on what day did the oldest leave in the last 12 months begin? */
  oldest_day?: DateText;
  /** On how many days does this person work in a normal week? */
  week_days?: Amount;
  /** How many whole days were taken in the same 12 months beside the whole weeks? (Holidays and days on which the company was closed do not count. For parts of a day give the hours instead and ask for the hours that are left.) */
  single_days?: Amount;
  /** If the 12 months are not counted backward: on what day did this leave year begin (January 1, the day of the fixed year, or the first day of the first leave)? */
  year_began?: DateText;
}

export interface LeaveLeftAnswers {
  /** the hours in twelve weeks */
  leave_whole: number;
  /** the leave used, in hours */
  leave_used: number;
  /** the leave that is left, in hours */
  leave_hours: number;
  /** the first day on which old leave comes back */
  days_come_back: string;
  /** the leave that is left, in working days */
  leave_days: number;
  /** the first day of twelve new weeks */
  new_weeks_on: string;
}

/** Concentration charge by counterparty (United States). Leave out what is not known; never guess. */
export interface NetCapitalFacts {
  /** What is the credit risk weight of the counterparty, in percent (the weight under the rule, such as 20 or 50, not the probability of default)? In percent. */
  risk_weight?: Amount;
  /** What is the current exposure to the counterparty? (The replacement value today of all its positions with the firm together, after the netting agreements and the collateral that the rule accepts.) */
  exposure?: Money;
  /** What is the firm's tentative net capital? (The net capital before the deductions for market risk and credit risk, not after them.) */
  capital?: Money;
}

export interface NetCapitalAnswers {
  /** the exposure over five percent of tentative net capital */
  excess: number;
  /** the concentration charge for the counterparty */
  charge: number;
  /** the exposure that can still be added without a charge */
  exposure_left: number;
}

/** Overtime pay under the Fair Labor Standards Act (United States). Leave out what is not known; never guess. */
export interface OvertimeFacts {
  /** Who controls the work: does it point to an employee (the company decides how, when and for what pay) or to a contractor (the worker runs a meaningful part of the business alone)? (Neutral: the facts point both ways, or do not show it.) */
  control?: "typical of a contractor" | "neutral" | "typical of an employee";
  /** Who invested more in the work: the company (employee) or the worker, at a comparable scale (contractor)? Compare what this one worker put in (tools, vehicle, helpers) with what the company put in. (Neutral: about even, or not known.) */
  investment?: "typical of a contractor" | "neutral" | "typical of an employee";
  /** Who decides whether the worker makes a profit or a loss: the company, by setting pay, hours and customers (employee), or the worker, by their own bids, costs and management (contractor)? (Neutral: the facts point both ways, or do not show it.) */
  opportunity?: "typical of a contractor" | "neutral" | "typical of an employee";
  /** Does the work need special skill and initiative in running a business (contractor), or not (employee)? (Neutral: a skilled trade, but little initiative of the worker's own.) */
  skill?: "typical of a contractor" | "neutral" | "typical of an employee";
  /** Is the relationship long, steady and exclusive (employee) or by the project and for several clients (contractor)? Look at how long it lasted and whether the worker in fact worked for others. (Neutral: the facts point both ways, or do not show it.) */
  permanency?: "typical of a contractor" | "neutral" | "typical of an employee";
  /** How many hours were worked in that week? (Take this week by itself, never an average over the pay period. Paid holidays, vacation, sick days and meal breaks free of all work are not hours worked; short breaks are, and so is extra work that the employer knew of, even if nobody asked for it.) In hours. */
  hours?: Amount;
  /** What is the regular rate per hour, without any overtime premium? (By the hour: that rate. By the day or job: the pay for the week divided by all hours worked. Salary: the salary divided by the hours it is meant to cover. Two rates: the average by hours. Commissions, extra pay for a shift and promised bonuses for the week come on top, divided by all hours worked; gifts, bonuses that were never promised, refunded expenses and pay for days off do not.) */
  regular_rate?: Money;
  /** How much was paid for the hours over forty, straight time included? (If a day rate, a commission or a bonus covers those hours, count the regular rate for each of them, and add any premium that was paid.) */
  overtime_paid?: Money;
  /** On which day did the week begin? (The salary levels changed on January 1, 2020. Give the first day of the workweek of the employer, not the day of payment.) */
  week_from?: DateText;
  /** Is the pay worked out by the hour, day or shift, rather than a fixed salary? (A fixed salary with extras on top, such as a commission or pay for extra hours, is a fixed salary.) */
  paid_by_day?: YesNo;
  /** What fixed amount is guaranteed for any week in which the person does any work, without board and lodging? ($0 if none. A monthly salary: times 12, divided by 52. A salary that is cut when there is less work or the work is not good enough is not guaranteed; one that is cut only for whole days taken off for private reasons is.) */
  weekly_guarantee?: Money;
  /** Is that guarantee close to what the person usually earns in a normal week? */
  guarantee_related?: YesNo;
  /** Is managing the business or a recognized department the person's main duty: the most important one, even if other work takes more hours? (For example planning and directing the work of others, hiring, training, setting hours and pay.) */
  management?: YesNo;
  /** Does the person regularly direct the work of at least two others? (Two full-time workers, or part-timers who together make up two.) */
  directs_two?: YesNo;
  /** Can the person hire or fire, or does their recommendation on hiring, firing, promotion or another change of somebody's position carry particular weight? */
  hires?: YesNo;
  /** What is the person's total pay for the year (any 52 weeks that the employer chose in advance, otherwise the calendar year), with commissions and promised bonuses, but without discretionary bonuses, board, lodging and benefits? (Employed for part of the year: what the pay comes to over 52 weeks. A payment that makes up the difference within a month after the year counts.) */
  annual_pay?: Money;
  /** Does the main duty include office or other non-manual work? (Not for production, maintenance, construction and similar work with the hands, however well paid, unless the person manages.) */
  office_work?: YesNo;
  /** What is the person's main duty, if it is not managing? Office work with judgment of one's own: work on policy or on running the business or that of its customers (finance, HR, marketing, purchasing, legal compliance), with real decisions on matters that count; not clerical work, not producing or selling what the company sells. A learned profession needs a specialized degree (engineer, accountant with CPA, registered nurse, scientist); a creative one invention or talent. Work on software or systems: analysis, design, programming, testing of programs; not help desk, repair or data entry. Sales outside the office: regularly at the customer's place, not by phone. A title alone decides nothing. */
  duty_kind?: "none of these" | "office work with judgment of one's own" | "a learned or creative profession" | "work on software or systems" | "the practice of law or medicine, or teaching at a school" | "sales outside the office";
}

export interface OvertimeAnswers {
  /** the worker is an employee */
  employee: boolean | number;
  /** the weekly salary that the exemption needs */
  salary_level: number;
  /** the yearly pay from which the easier test is enough */
  high_level: number;
  /** the employee is paid on a salary basis */
  salary_basis: boolean;
  /** the employee is exempt from overtime */
  exempt: boolean;
  /** the weekly salary that is missing to the level of the exemption */
  salary_missing: number;
  /** the yearly pay that is missing for the easier test */
  pay_missing: number;
  /** the time over forty hours */
  overtime_hours: number;
  /** the overtime pay owed for the week */
  overtime_owed: number;
  /** the overtime pay still owed for the week */
  overtime_short: number;
  /** the employer must pay overtime */
  pay_overtime: Verdict;
}

/** Accredited investors under Regulation D (United States). Leave out what is not known; never guess. */
export interface AccreditedFacts {
  /** Is the investor a person (and not a company, a fund or a trust)? */
  is_person?: YesNo;
  /** What did the investor alone earn in the last full year before the investment? */
  income_last?: Money;
  /** What did the investor alone earn in the year before that? */
  income_before?: Money;
  /** What did the investor and their spouse or partner earn together in the last full year? (the investor's own income if there is no partner) */
  joint_last?: Money;
  /** What did the two earn together in the year before that? */
  joint_before?: Money;
  /** Can the investor reasonably expect to reach that level of income again this year? */
  income_expected?: YesNo;
  /** What is everything worth that the investor owns, leaving out the home they live in? (A second home or a rented-out house counts. What a spouse, or a partner who lives with them like one, owns may be added, even if nothing is owned together and only one of them invests.) */
  assets?: Money;
  /** What does the investor owe, leaving out debts secured by the home? (with the debts of a spouse or partner whose property was added) */
  debts?: Money;
  /** What is the home worth that the investor lives in? ($0 if they own none) */
  home_value?: Money;
  /** How much debt is secured by the home today (mortgage, home equity loan)? */
  home_debt?: Money;
  /** How much debt was secured by the home 60 days before the investment? */
  home_debt_before?: Money;
  /** If that debt went up in the last 60 days, was it to buy the home? */
  home_debt_to_buy?: YesNo;
  /** Is the investor a director, an executive officer or a general partner of the company that sells the securities, or of its general partner? (An executive officer is the president, a vice president in charge of a main unit or function, or somebody else who makes policy; a title alone is not enough.) */
  insider?: YesNo;
  /** Does the investor hold a Series 7, Series 65 or Series 82 license in good standing? (An exam that was only passed is not a license. Others, such as Series 63 or 66, a CFA or a CPA, do not count.) */
  licensed?: YesNo;
  /** Is the seller a private fund, and is the investor one of the knowledgeable employees of the fund or of its manager: an executive officer, director, trustee, general partner or advisory board member, or an employee who has taken part in its investment work for at least 12 months (not clerical or administrative work)? */
  fund_employee?: YesNo;
  /** What kind of entity is the investor? Take the first that fits. (A small business investment company and a business development company belong to the first kind; a venture or hedge fund is a partnership or limited liability company; a business trust counts as a corporation.) */
  entity_kind?: "a bank, a broker-dealer, an insurer, a registered or exempt investment adviser, or a registered fund" | "a corporation, a partnership, a limited liability company or a charity" | "a trust" | "another kind of entity";
  /** What are the total assets of the entity? */
  entity_assets?: Money;
  /** How much does the entity own in investments? */
  entity_investments?: Money;
  /** Was the entity set up in order to buy these very securities? */
  formed_to_invest?: YesNo;
  /** Is every single equity owner of the entity an accredited investor? (If an owner is itself an entity, look through it to the people behind it. An ordinary trust has beneficiaries and no equity owners, so the answer for it is no.) */
  owners_accredited?: YesNo;
  /** Does somebody with enough knowledge of finance and business to judge the investment direct the purchase for the trust? */
  trust_directed?: YesNo;
  /** Does the company have good reason to believe that the investor is accredited (for example, from a careful questionnaire)? */
  believed?: YesNo;
}

export interface AccreditedAnswers {
  /** the debt on the home above its value */
  home_debt_above: number;
  /** the debt on the home up to its value */
  home_debt_now_inside: number;
  /** the debt on the home up to its value sixty days earlier */
  home_debt_before_inside: number;
  /** the recent debt on the home that counts */
  home_debt_new: number;
  /** the net worth of the investor for this rule */
  net_worth: number;
  /** the investor is accredited */
  accredited: boolean;
  /** the net worth that is missing to the line of $1,000,000 */
  worth_missing: number;
  /** the company may count the investor as accredited */
  counts_as_accredited: boolean;
}

/** Bad actor disqualification in private rounds (United States). Leave out what is not known; never guess. */
export interface BadActorFacts {
  /** What is this person's part in the round? (Say that it is a shareholder only if no other part fits. An affiliated company counts only if it issues securities too. A promoter is somebody who took the lead in founding the company. The people of a fund manager or of a paid finder are their directors, executive officers, general partners, managing members and officers who take part in the offering. Ordinary employees and advisers: none of these.) */
  role?: "the company itself, or a predecessor or an affiliated company" | "a director, an executive officer, a general partner or a managing member" | "another officer who takes part in the offering" | "a shareholder" | "a promoter" | "the manager of an investment fund that sells, or one of its people" | "somebody paid to find investors, or one of their people" | "none of these";
  /** What percentage of the votes in the company does this person hold, also through others? (Go by votes and not by the number of shares.) In percent. */
  voting_power?: Amount;
  /** Which of these has happened to this person? (Convictions and court orders count only if they are about buying or selling securities, false filings with the SEC, or the business of a broker, dealer, adviser or paid finder. Regulators are the State authorities for securities, banks and insurance, the federal banking agencies, the CFTC and the credit union agency. A cease-and-desist order counts only for intentional fraud or unregistered sales. Charges, investigations, private lawsuits and other crimes: none of these. If several fit, ask about each one.) */
  event?: "a conviction about securities, a false filing with the SEC or the business of a securities professional" | "a court order that forbids conduct about securities" | "an order of a state or federal regulator that bars the person" | "a final order of a regulator for fraud or deception" | "an SEC order that suspends, limits or bars a broker or an adviser" | "an SEC order to cease and desist from fraud or from unregistered sales" | "a suspension or expulsion from a securities exchange or a self-regulatory body" | "a stop order against a registration statement or a Regulation A offering" | "a false representation order of the Postal Service" | "none of these";
  /** On which date was the conviction or the order entered? (Not the day of the acts or of the charge.) */
  event_on?: DateText;
  /** Does that order, bar or suspension still bind the person on the day of the sale? */
  in_force?: YesNo;
  /** On which date are the securities sold? (With several closings: ask about each one.) */
  sold_on?: DateText;
  /** Has the SEC waived the disqualification, or has the court or regulator advised in writing that its order should not disqualify? */
  excused?: YesNo;
  /** Did the company ask everybody concerned, and still not know and have no way to know? */
  could_not_know?: YesNo;
  /** Did each buyer get a written description of that event a reasonable time before buying? */
  told_buyers?: YesNo;
}

export interface BadActorAnswers {
  /** the rule looks at this person */
  covered: boolean;
  /** the last day on which a conviction counts */
  conviction_counts_until: string;
  /** the last day on which the event can close the exemption, for events that fade with time */
  event_counts_until: string;
  /** the event is of a kind and an age that disqualifies */
  triggering: boolean;
  /** this person closes the exemption to the company */
  disqualified: boolean;
  /** the company must tell every buyer about the old event */
  tell_old_events: Verdict;
}

/** Reports of beneficial owners to FinCEN (United States). Leave out what is not known; never guess. */
export interface OwnerReportsFacts {
  /** Under which law was the company formed: that of a foreign country, or of a State such as Delaware? */
  formed_abroad?: YesNo;
  /** Has it registered to do business in a State, a U.S. territory or on tribal land by filing a document with the secretary of state or a similar office? (Customers, a bank account or a tax number there are not a registration.) */
  registered?: YesNo;
  /** On which date did the company get notice that it was registered, or the State first publish it (the earlier of the two)? */
  known_on?: DateText;
  /** How many full-time employees does the company itself have in the United States? (At least 30 hours a week on average; leave out contractors and the staff of affiliated companies.) */
  staff?: Amount;
  /** Does it regularly do business at an office in the United States that it owns or rents and that is its own (not a mailbox, and not the place of an unrelated company)? */
  us_office?: YesNo;
  /** What U.S. gross receipts did its federal tax return for the last year show? ($0 if it filed none; with a consolidated return, the amount for the whole group) */
  us_receipts?: Money;
  /** Is it one of these: a company that reports to the SEC or is registered with it (broker-dealer, exchange, clearing agency, investment company or adviser); a venture capital fund adviser that files Form ADV; a bank, a credit union or a holding company of banks; a money services business registered with FinCEN; an insurance company, or a licensed insurance agency with a U.S. office; a firm registered with the CFTC; an accounting firm registered with the PCAOB; a public utility; a government body; a tax-exempt body; or a company whose ownership interests are all owned or controlled by one of these (not by a money services business) or by a large operating company (more than 20 full-time U.S. staff, a U.S. office and over $5,000,000 of U.S. receipts)? (A foreign investment fund run by a bank, broker or adviser: say no, it still has to report.) */
  other_exemption?: YesNo;
  /** What is the date today? */
  today?: DateText;
  /** Has the company filed its first report? */
  report_filed?: YesNo;
  /** On which date? */
  report_filed_on?: DateText;
  /** About one owner (a person, also behind other companies): is this owner a U.S. citizen or a U.S. resident for tax purposes, for example with a green card? */
  owner_us?: YesNo;
  /** What percentage of the ownership interests does this owner own or control, directly or through others? (With shares: the larger of the share of the votes and the share of the value. Count the owner's options, warrants, SAFEs and convertible notes as exercised. Leave out what is held only on behalf of somebody else, a right to inherit, and plain loans.) In percent. */
  owner_share?: Amount;
  /** Does this owner exercise substantial control: as a senior officer (president, chief executive, financial or operating officer, general counsel or the like), with the power to appoint or remove one or most of the board, or with substantial influence on important decisions (budget, large contracts, financing, sale, line of business)? (Not somebody who is only an employee below that level or only a lender.) */
  owner_control?: YesNo;
}

export interface OwnerReportsAnswers {
  /** the exemption for large operating companies fits */
  large_exempt: boolean;
  /** the company is a reporting company */
  reporting: boolean;
  /** the last day for the first report */
  report_due: string;
  /** the company must report its owners to FinCEN */
  file_report: Verdict;
  /** the owner is a beneficial owner */
  beneficial_owner: boolean;
  /** this owner has to be named in the report */
  owner_named: boolean;
}

/** Foreign investors: when a filing with CFIUS is mandatory (United States). Leave out what is not known; never guess. */
export interface ForeignInvestorFacts {
  /** Is the investor a foreign person: somebody who is not a U.S. citizen (also with a green card), a foreign government, a company or fund formed abroad and run or mainly traded from abroad (unless U.S. citizens own most of it in the end), or any entity that one of these controls (also a fund whose general partner is foreign)? */
  foreign?: YesNo;
  /** Does the investor meet every condition for an excepted investor from Australia, Canada, New Zealand or the United Kingdom? (A person: a citizen of one of them and of no other foreign country. A company, with each of its parents: formed and run there or in the United States, at least 75 percent of its board and every holder of 10 percent or more from there or from the United States, at least 80 percent of it (listed there or in the United States: more than half) owned from there or from the United States, and no penalty or finding by CFIUS, the sanctions office or the export authorities in the last five years.) */
  excepted?: YesNo;
  /** Is the investor a fund that is managed only by a general partner who is not a foreign person, and do its foreign limited partners have no control over its decisions (also not through an advisory board, or by choosing, dismissing or paying the general partner) and no access to material nonpublic technical information? */
  us_run_fund?: YesNo;
  /** What percentage of the votes in the investor (for a fund: of its general partner, not of the limited partners) does a single foreign government hold, with its regional governments? (Its share in a parent of the investor counts in full, as if the parent held all of the investor.) In percent. */
  government_share?: Amount;
  /** Is it the government of an excepted foreign state: Australia, Canada, New Zealand or the United Kingdom? */
  excepted_state?: YesNo;
  /** Does the company produce, design, test, manufacture or develop a critical technology: something on the munitions list; something on the Commerce Control List because of national security, missiles, chemical, biological or nuclear weapons, regional stability or surreptitious listening (this can include encryption software); listed nuclear equipment; select agents and toxins; or an emerging technology controlled for export? (Being able to make it is enough. Only buying it or building it into something else is not.) */
  makes_critical?: YesNo;
  /** Does the company perform a function listed in appendix A for critical infrastructure (for example, run an internet exchange point or a data center on a military base)? (Selling ordinary off-the-shelf parts or software for it does not count.) */
  infrastructure?: YesNo;
  /** Does the company keep or collect, itself or through others, sensitive personal data of U.S. citizens: genetic test results, however few; or data on financial distress, credit reports, insurance applications, health, private messages, location, biometrics, government ID cards or security clearances, if it has them on more than one million people within 12 months, aims at that as part of its main product, or serves U.S. security agencies, the military or their staff? (Not data on its own employees or from public records.) */
  sensitive_data?: YesNo;
  /** Would a U.S. license or other authorization be needed to export that technology to the country of the investor (its main place of business, or a person's nationality), or to that of somebody who holds 25 percent or more of the votes in it (for a fund: in its general partner)? Answer as if there were no license exceptions. */
  license_needed?: YesNo;
  /** Is every such technology and person eligible for one of these license exceptions: 15 CFR 740.13 (public software and technology), 740.17(b) (encryption) or 740.20(c)(1) (allied countries)? */
  exception_fits?: YesNo;
  /** What percentage of the votes in the company will the investor hold after the deal, directly and indirectly, with what it held before? In percent. */
  voting_share?: Amount;
  /** Will the investor get control, that is, the power to decide important matters of the company, alone or with others who act with it (a veto over the budget, large contracts, new business or senior officers can be enough)? (The usual protections of a minority do not count: a veto over selling the whole company or bankruptcy, a right to keep its share in new rounds, no change to its class of stock.) */
  control?: YesNo;
  /** Will the investor have access to material nonpublic technical information of the company: know-how needed to design, make or test the critical technology, or about how the infrastructure is built, run or secured? (Financial information does not count.) */
  gets_information?: YesNo;
  /** Will the investor get a seat on the board or a similar body, an observer there, or the right to nominate somebody? */
  board_right?: YesNo;
  /** Will the investor be involved, other than by voting shares, in decisions about the sensitive data, the critical technology or the infrastructure? */
  takes_part?: YesNo;
  /** On which date does the investment close? */
  closing_on?: DateText;
  /** Have the parties submitted a declaration or a notice to CFIUS? */
  submitted?: YesNo;
  /** On which date? */
  submitted_on?: DateText;
  /** Has CFIUS told the parties in writing that it has concluded all action, or that it cannot complete action on the declaration? */
  cfius_done?: YesNo;
}

export interface ForeignInvestorAnswers {
  /** the company is a TID business */
  tid: boolean;
  /** the deal is a covered investment */
  covered_investment: boolean;
  /** CFIUS can review the deal under these rules */
  covered: boolean;
  /** the rule for investors of a foreign government asks for a filing */
  state_backed: boolean;
  /** the rule for critical technologies asks for a filing */
  critical_tech: boolean;
  /** a filing with CFIUS is mandatory */
  mandatory: boolean;
  /** the last day to submit */
  last_day: string;
  /** the parties must submit the deal to CFIUS thirty days before closing */
  file: Verdict;
}

/** Regulation Crowdfunding (United States). Leave out what is not known; never guess. */
export interface CrowdfundingFacts {
  /** Is the investor a person (and not a company, a fund or a trust)? */
  is_person?: YesNo;
  /** What did the investor alone earn in the last full year before the investment? */
  income_last?: Money;
  /** What did the investor alone earn in the year before that? */
  income_before?: Money;
  /** What did the investor and their spouse or partner earn together in the last full year? (the investor's own income if there is no partner) */
  joint_last?: Money;
  /** What did the two earn together in the year before that? */
  joint_before?: Money;
  /** Can the investor reasonably expect to reach that level of income again this year? */
  income_expected?: YesNo;
  /** What is everything worth that the investor owns, leaving out the home they live in? (A second home or a rented-out house counts. What a spouse, or a partner who lives with them like one, owns may be added, even if nothing is owned together and only one of them invests.) */
  assets?: Money;
  /** What does the investor owe, leaving out debts secured by the home? (with the debts of a spouse or partner whose property was added) */
  debts?: Money;
  /** What is the home worth that the investor lives in? ($0 if they own none) */
  home_value?: Money;
  /** How much debt is secured by the home today (mortgage, home equity loan)? */
  home_debt?: Money;
  /** How much debt was secured by the home 60 days before the investment? */
  home_debt_before?: Money;
  /** If that debt went up in the last 60 days, was it to buy the home? */
  home_debt_to_buy?: YesNo;
  /** Is the investor a director, an executive officer or a general partner of the company that sells the securities, or of its general partner? (An executive officer is the president, a vice president in charge of a main unit or function, or somebody else who makes policy; a title alone is not enough.) */
  insider?: YesNo;
  /** Does the investor hold a Series 7, Series 65 or Series 82 license in good standing? (An exam that was only passed is not a license. Others, such as Series 63 or 66, a CFA or a CPA, do not count.) */
  licensed?: YesNo;
  /** Is the seller a private fund, and is the investor one of the knowledgeable employees of the fund or of its manager: an executive officer, director, trustee, general partner or advisory board member, or an employee who has taken part in its investment work for at least 12 months (not clerical or administrative work)? */
  fund_employee?: YesNo;
  /** What kind of entity is the investor? Take the first that fits. (A small business investment company and a business development company belong to the first kind; a venture or hedge fund is a partnership or limited liability company; a business trust counts as a corporation.) */
  entity_kind?: "a bank, a broker-dealer, an insurer, a registered or exempt investment adviser, or a registered fund" | "a corporation, a partnership, a limited liability company or a charity" | "a trust" | "another kind of entity";
  /** What are the total assets of the entity? */
  entity_assets?: Money;
  /** How much does the entity own in investments? */
  entity_investments?: Money;
  /** Was the entity set up in order to buy these very securities? */
  formed_to_invest?: YesNo;
  /** Is every single equity owner of the entity an accredited investor? (If an owner is itself an entity, look through it to the people behind it. An ordinary trust has beneficiaries and no equity owners, so the answer for it is no.) */
  owners_accredited?: YesNo;
  /** Does somebody with enough knowledge of finance and business to judge the investment direct the purchase for the trust? */
  trust_directed?: YesNo;
  /** Does the company have good reason to believe that the investor is accredited (for example, from a careful questionnaire)? */
  believed?: YesNo;
  /** On which day is the offering made, or does the investor buy? (the limits changed on March 15, 2021 and September 20, 2022) */
  cf_day?: DateText;
  /** How much has the company sold under Regulation Crowdfunding in the last 12 months, this offering included? (Add what predecessors and companies under the same control sold in this way; leave out money raised in other ways, such as under Regulation D. To learn how much can still be raised, give only what is sold so far.) (Total within any 365 days in a row, which can touch 2 calendar years.) */
  cf_sold?: Money;
  /** Is the company organized under the laws of a State, a territory or the District of Columbia? */
  us_company?: YesNo;
  /** Does the company have to file reports with the SEC under the Exchange Act, like a listed company? (Yearly reports under Regulation Crowdfunding or Regulation A are not meant.) */
  cf_reports_to_sec?: YesNo;
  /** Is the company an investment company or a fund (its business is holding securities), or is it none only through an exception in section 3(b) or 3(c) of the Investment Company Act, such as private funds and many businesses that buy loans or mortgages? */
  cf_is_fund?: YesNo;
  /** Is the company, a director, officer, general partner or managing member, a holder of 20 percent of the votes, a promoter or a paid finder disqualified for a past securities conviction or order (see bad_actor)? */
  cf_disqualified?: YesNo;
  /** Did the company sell under Regulation Crowdfunding before, and is a yearly report that was due in the last two years still missing? (A report that was filed late is no longer missing.) */
  cf_late_reports?: YesNo;
  /** Is the company without a specific plan, or does it only plan to merge with some company not yet named? */
  cf_no_plan?: YesNo;
  /** Does the offering run only on one SEC-registered funding portal or broker-dealer platform? */
  on_platform?: YesNo;
  /** Did the company file Form C and give investors what it must contain? */
  cf_disclosed?: YesNo;
  /** How much does the company offer (the highest amount that it will accept, if that is more than the target), plus what was sold under Regulation Crowdfunding in the 12 months before, by companies under the same control too? */
  target?: Money;
  /** Is this the first offering under Regulation Crowdfunding of the company, its predecessors and all companies under the same control? */
  first_cf?: YesNo;
  /** How much has this investor bought in all Regulation Crowdfunding offerings in the last 12 months, this purchase included? (To learn how much more the investor can buy, give only what is bought so far.) (If the income or net worth is counted together with a spouse: what both bought.) (Total within any 365 days in a row, which can touch 2 calendar years.) */
  cf_bought?: Money;
  /** What is the investor's annual income (alone, or with a spouse if they invest within one common limit)? */
  cf_income?: Money;
  /** Does the post or ad mention any term: the amount, the kind of security, the price, the closing date, the use of the money, or the progress? (Saying only that the company raises money on the platform names none.) */
  ad_names_terms?: YesNo;
  /** Is the message limited to: that the offering exists, the name of and a link to the platform, the terms, and the company's name, address, phone, website, an email address and a brief description of its business? (Praise, customer quotes, results or forecasts are more than that.) */
  ad_minimal?: YesNo;
  /** Is it posted in the platform's own channels, by somebody who says that they speak for the company? */
  ad_on_platform?: YesNo;
  /** On which day did the company's last fiscal year end? */
  year_end?: DateText;
  /** What is the date today? */
  cf_today?: DateText;
  /** Has the company filed Form C-AR for that year and posted it on its site? */
  report_filed?: YesNo;
  /** How many annual reports has the company filed since it last sold under this exemption? */
  reports_filed?: Amount;
  /** How many holders of record does the company have? */
  cf_holders?: Amount;
  /** What are the company's total assets? */
  cf_assets?: Money;
  /** Have all the securities sold in crowdfunding been bought back, by the company or somebody else, or paid off in full? */
  cf_bought_back?: YesNo;
  /** On which date were the securities issued to the investor? */
  issued_on?: DateText;
  /** On which date does the investor want to sell or give them on? */
  resold_on?: DateText;
  /** Who gets the securities? (Family: children, grandchildren, parents, grandparents, spouse or partner living together, brothers and sisters, step and adoptive relations and in-laws; not cousins, uncles or friends. Take the last option only if no other fits.) */
  resale_to?: "the company" | "an accredited investor" | "a family member, a trust of the investor or of family, or somebody after a death or divorce" | "a buyer in a registered offering" | "somebody else";
}

export interface CrowdfundingAnswers {
  /** the debt on the home above its value */
  home_debt_above: number;
  /** the debt on the home up to its value */
  home_debt_now_inside: number;
  /** the debt on the home up to its value sixty days earlier */
  home_debt_before_inside: number;
  /** the recent debt on the home that counts */
  home_debt_new: number;
  /** the net worth of the investor for this rule */
  net_worth: number;
  /** the investor is accredited */
  accredited: boolean;
  /** the net worth that is missing to the line of $1,000,000 */
  worth_missing: number;
  /** the company may count the investor as accredited */
  counts_as_accredited: boolean;
  /** the income or the net worth by which the limit is measured */
  wealth: number;
  /** the most that the investor may put into crowdfunding in twelve months */
  cf_limit: number;
  /** the investor must stay within the crowdfunding limit */
  stay_in_limit: Verdict;
  /** the amount that the investor may still buy under the crowdfunding limit */
  cf_investor_left: number;
  /** the company may use Regulation Crowdfunding */
  cf_company_fits: boolean;
  /** the message is allowed */
  ad_allowed: boolean;
  /** the most that a company may raise by crowdfunding in twelve months */
  cf_cap: number;
  /** the amount that the company may still raise by crowdfunding */
  cf_company_left: number;
  /** the offering is exempt under Regulation Crowdfunding */
  exempt_cf: boolean;
  /** the financial statements must be audited */
  audit_needed: boolean;
  /** the financial statements must at least be reviewed by an independent accountant */
  review_needed: boolean;
  /** the last day for the yearly report */
  report_due: string;
  /** the company may stop its yearly reports */
  reports_end: boolean;
  /** the company must file a yearly report */
  yearly_report: Verdict;
  /** the first day on which the securities may be passed on to anybody */
  cf_free_from: string;
  /** the investor may pass the securities on */
  may_resell: boolean;
}

/** Form D: the notice after a private round (United States). Leave out what is not known; never guess. */
export interface FormDFacts {
  /** Does the company rely on Rule 504, Rule 506(b) or Rule 506(c) for the round? (Most SAFE and priced rounds do. Regulation Crowdfunding, Regulation A, Regulation S, Rule 701 and section 4(a)(2) alone are not meant.) */
  uses_reg_d?: YesNo;
  /** On which date was the first investor bound to invest (the first signed SAFE, note or purchase agreement, even if the money arrives later or the round closes later)? */
  first_sale?: DateText;
  /** Is the filing day (the 15th day, or the Monday after it if that is a weekend) a federal holiday? */
  due_day_holiday?: YesNo;
  /** What is the date today? */
  today?: DateText;
  /** Has the company filed Form D for this round? */
  form_filed?: YesNo;
  /** On which date was it filed? */
  form_filed_on?: DateText;
  /** Is the company still selling in the same offering? */
  still_selling?: YesNo;
  /** On which date was the last Form D or amendment for this offering filed? */
  last_notice_on?: DateText;
  /** Has an amendment been filed since the change? */
  amended?: YesNo;
  /** Is there a material mistake in the Form D that was filed? */
  mistake?: YesNo;
  /** What total offering amount does the last filing give? */
  amount_filed?: Money;
  /** What is the total offering amount now? */
  amount_now?: Money;
  /** Has anything else in the notice changed, for example a new director, executive officer or promoter, or the exemption claimed? These changes do not count: addresses and roles of people already named, States of solicitation, revenues, the amount sold or left, the number of investors (unless more than 35 are now not accredited), a minimum investment that went up or fell by at most 10 percent, and commissions or payments to insiders that fell or rose by at most 10 percent. */
  other_change?: YesNo;
  /** Has a court ever enjoined the company, a predecessor or an affiliate for failing to file Form D? */
  enjoined?: YesNo;
  /** Has the SEC decided, for good cause, that the exemption need not be denied? */
  sec_relief?: YesNo;
}

export interface FormDAnswers {
  /** the fifteenth day after the first sale */
  fifteenth_day: string;
  /** the number of days from Monday January 5, 1970 to the fifteenth day */
  days_since_monday: number;
  /** the number of whole weeks in those days */
  whole_weeks: number;
  /** the place of the fifteenth day in its week with Monday as 0 */
  weekday: number;
  /** the first weekday on or after the fifteenth day */
  filing_day: string;
  /** the last day for Form D */
  form_due: string;
  /** the company must file Form D */
  file_form_d: Verdict;
  /** the last day for the yearly amendment */
  next_year_due: string;
  /** the company must renew Form D within a year of the last filing */
  renew_form_d: Verdict;
  /** something in Form D must be corrected or reported */
  change_counts: boolean;
  /** the company must amend Form D as soon as practicable */
  amend_form_d: Verdict;
  /** the filing rule closes Rules 504 and 506 to the company */
  barred_for_filing: boolean;
}

/** Venture capital funds and the registration of their advisers (United States). Leave out what is not known; never guess. */
export interface FundAdviserFacts {
  /** Does the fund tell investors that it pursues a venture capital strategy? (If it is established, for example by counsel, that the fund is a venture capital fund under this rule, give is_vc_fund as a fact and leave out the other facts about the fund itself.) */
  venture_strategy?: YesNo;
  /** How much capital had the investors paid in and still promised to the fund in all right after that purchase? (The rule looks at the moment of each purchase: what investors signed at a later closing does not count yet. With a list of closings, add up those until the day of the purchase.) */
  commitments?: Money;
  /** Right after its latest purchase of that kind, how much did the fund hold in anything other than shares got directly from private companies (convertible notes included, and what it got in exchange for such shares) and short-term cash: shares bought from other holders, tokens, stock of listed or reporting companies, plain loans, stakes in other funds? (At cost or at fair value, always the same way. Cash, money market funds and Treasuries of at most 60 days are short-term; longer ones count here.) */
  other_assets?: Money;
  /** How much does the fund borrow, owe or guarantee in all, guarantees for its portfolio companies included? */
  borrowed?: Money;
  /** For how many days does that borrowing run, without renewal? (leave out guarantees for its portfolio companies up to the value of its stake) In days. */
  borrowed_days?: Amount;
  /** Can investors ordinarily withdraw or redeem (as in a hedge fund)? */
  redeemable?: YesNo;
  /** Is the fund registered under the Investment Company Act, or has it chosen to be a business development company? */
  fund_registered?: YesNo;
  /** Is every client of the manager a venture capital fund in this sense? */
  all_venture?: YesNo;
  /** Does the manager advise only private funds (and no separate accounts for individuals or companies)? (A vehicle for a single deal that relies on section 3(c)(1) or 3(c)(7) is a private fund. With a main office abroad: look only at clients in the United States and at what is managed from there.) */
  only_private_funds?: YesNo;
  /** What are the regulatory assets under management of all its private funds together (value of the holdings plus uncalled commitments, without taking off debts)? (With a main office abroad: only what is managed from a place in the United States.) */
  fund_assets?: Money;
  /** Is the manager's main office in the United States? */
  us_office?: YesNo;
}

export interface FundAdviserAnswers {
  /** the room for other assets */
  basket: number;
  /** the most that the fund may borrow */
  leverage_room: number;
  /** the money that can still go into other assets */
  basket_left: number;
  /** the money that the fund can still borrow */
  borrowing_left: number;
  /** the fund is a venture capital fund */
  is_vc_fund: boolean;
  /** the adviser need not register with the SEC */
  adviser_exempt: boolean;
  /** the adviser must still file reports as an exempt adviser */
  must_report: boolean;
}

/** Too many shareholders: registration under section 12(g) (United States). Leave out what is not known; never guess. */
export interface RecordHoldersFacts {
  /** On which day did the company's last fiscal year end? */
  fiscal_year_end?: DateText;
  /** What were the company's total assets on that day? */
  total_assets?: Money;
  /** On that day, how many people and organizations were in the company's books as holders of one class of shares (for example common stock), leaving out those who got them as staff and those who got them in crowdfunding? (A company, a fund or a trust counts as one holder, and so do people who own shares together. Somebody who bought shares from an employee counts here.) */
  holders?: Amount;
  /** How many of those are not accredited investors? (Go by the last day of the fiscal year, not by the day on which they bought.) */
  plain_holders?: Amount;
  /** How many people hold shares that they got under an employee compensation plan: staff, former staff, directors, contractors and advisers, and staff of a company that was bought whose plan shares were exchanged? (Exercised options and stock, not options that are still open; count nobody twice who was counted above.) */
  staff_holders?: Amount;
  /** How many of those staff holders are not accredited investors on that day? */
  staff_plain?: Amount;
  /** Were the staff's shares issued in transactions exempt from registration, for example under Rule 701? */
  staff_exempt?: YesNo;
  /** How many people hold shares that they got under Regulation Crowdfunding? (count nobody twice who was counted above) */
  crowd_holders?: Amount;
  /** How many of those crowdfunding holders are not accredited investors on that day? */
  crowd_plain?: Amount;
  /** Has the company filed every annual report that Regulation Crowdfunding asks for? */
  crowd_reports?: YesNo;
  /** Does a transfer agent registered with the SEC keep the records of the crowdfunding shares? */
  crowd_agent?: YesNo;
  /** Is the company a bank, a bank holding company or a savings and loan holding company? */
  is_bank?: YesNo;
  /** On which date did the company file its registration statement on Form 10? */
  registered_on?: DateText;
  /** Has the company filed a registration statement for this class of shares? */
  registered?: YesNo;
  /** What is the date today? */
  date_now?: DateText;
}

export interface RecordHoldersAnswers {
  /** the crowdfunding shares are left out of the count */
  crowd_left_out: boolean;
  /** the staff shares are left out of the count */
  staff_left_out: boolean;
  /** the crowdfunding holders that count */
  crowd_counted: number;
  /** the crowdfunding holders without accreditation that count */
  crowd_plain_counted: number;
  /** the staff holders that count */
  staff_counted: number;
  /** the staff holders without accreditation that count */
  staff_plain_counted: number;
  /** the number of holders of record that count */
  counted: number;
  /** the number of holders without accreditation that count */
  counted_plain: number;
  /** the holders that can still be added to a company with assets above $10,000,000 before it must register */
  holders_left: number;
  /** the holders without accreditation that can still be added to a company with assets above $10,000,000 before it must register */
  plain_left: number;
  /** the company must register its shares with the SEC */
  must_register: boolean;
  /** the last day for the registration statement */
  register_by: string;
  /** the company must file a registration statement */
  register: Verdict;
}

/** Premerger notification: the Hart-Scott-Rodino Act (United States). Leave out what is not known; never guess. */
export interface MergerFilingFacts {
  /** What does the buyer get? (Stock that votes for directors now is voting stock, preferred stock too, and so is a merger. What can vote only after a conversion or an exercise, stock without a vote, and loans are the third kind. If it gets several, take the voting stock or the assets, and leave the third kind out of the value.) */
  bought?: "voting stock" | "assets of a business" | "a SAFE, a note, a warrant or an option that does not vote yet";
  /** After the deal, what will all the voting stock and assets of this company be worth that the buyer holds, together with what the buyer held before? (Add what its parent, companies under the same control, a spouse and minor children hold. Leave out SAFEs, notes, warrants and options that do not vote yet. Founders and funds count as buyers too.) */
  held_after?: Money;
  /** What is the larger of the buyer's total assets and its yearly net sales, with everything under the same control? */
  buyer_size?: Money;
  /** What are the total assets of the company that is bought, together with its parent and everything else under the same control (on the last regular balance sheet, cash included)? */
  target_assets?: Money;
  /** What are the yearly net sales of the company that is bought, together with its parent and everything else under the same control? */
  target_sales?: Money;
  /** Is that company engaged in manufacturing: does it make goods and earn more than $1,000,000 a year with them? (Software and services are not manufacturing.) */
  manufacturing?: YesNo;
  /** Does the buyer only invest, with no intention to take part in basic business decisions? (Against it speak a board seat or the right to name a director or officer, proposals to the shareholders, and being a competitor.) */
  passive?: YesNo;
  /** What percentage of the voting stock will the buyer hold afterwards? In percent. */
  share_after?: Amount;
  /** Did the buyer already hold at least 50 percent of the voting stock before this deal? */
  half_before?: YesNo;
  /** Does the buyer's percentage of the votes go up through this deal? (it does not, for example, in a round where everybody buys their part) */
  share_grows?: YesNo;
  /** Is it a cash tender offer? */
  cash_tender?: YesNo;
  /** On which date did the FTC and the Department of Justice receive, or will they receive, the complete filings of both sides (in a tender offer: of the buyer)? */
  received_on?: DateText;
  /** Have the filings been made? */
  filed?: YesNo;
  /** Is the day on which the wait would end (or the Monday after it) a legal public holiday? */
  end_day_holiday?: YesNo;
  /** Has either agency sent a request for additional information? */
  second_request?: YesNo;
  /** Have the agencies granted early termination? */
  cleared_early?: YesNo;
  /** On which date does the deal close? */
  closing_on?: DateText;
}

export interface MergerFilingAnswers {
  /** the value above which every deal counts */
  large_deal: number;
  /** the value above which a deal counts if the companies are large enough */
  small_deal: number;
  /** the size that the smaller of the two companies needs */
  small_size: number;
  /** the size that the larger of the two companies needs */
  large_size: number;
  /** the companies are large enough */
  size_met: boolean;
  /** the deal reaches the thresholds */
  reportable: boolean;
  /** the highest value that can be held without a filing */
  most_unfiled: number;
  /** the value that can be added without a filing */
  more_unfiled: number;
  /** the deal is exempt */
  exempt: boolean;
  /** both sides must file and wait */
  must_file: boolean;
  /** the first step of the old filing fees */
  old_step_1: number;
  /** the second step of the old filing fees */
  old_step_2: number;
  /** the filing fee */
  fee: number;
  /** the last day of the wait before weekends and holidays */
  wait_end: string;
  /** the number of days from Monday January 5, 1970 to that day */
  days_since_monday: number;
  /** the number of whole weeks in those days */
  whole_weeks: number;
  /** the place of that day in its week with Monday as 0 */
  weekday: number;
  /** the first weekday on or after the end of the wait */
  end_weekday: string;
  /** the last day of the wait */
  last_wait_day: string;
  /** the first day on which the deal may close if a filing is needed */
  first_closing: string;
  /** the parties must not close before the wait is over */
  wait: Verdict;
}

/** Two rounds close in time: integration under Rule 152 (United States). Leave out what is not known; never guess. */
export interface TwoRoundsFacts {
  /** What kind of round was the first? (Not in public: Rule 506(b), section 4(a)(2), as a rule Rule 504. In public: Rule 506(c), Regulation A, Regulation Crowdfunding, Rule 147A.) */
  first_kind?: "a round that may not be offered in public, such as Rule 506(b)" | "a round that may be offered in public, such as Rule 506(c) or Regulation Crowdfunding" | "grants to the team under Rule 701 or an employee plan, or sales abroad under Regulation S";
  /** What kind of round is the second? (Not in public: Rule 506(b), section 4(a)(2), as a rule Rule 504. In public: Rule 506(c), Regulation A, Regulation Crowdfunding, Rule 147A.) */
  second_kind?: "a round that may not be offered in public, such as Rule 506(b)" | "a round that may be offered in public, such as Rule 506(c) or Regulation Crowdfunding" | "a registered offering, such as an IPO" | "grants to the team under Rule 701 or an employee plan, or sales abroad under Regulation S";
  /** On which date did the first round end: the day on which all its money was bound or the day on which the company stopped making offers, whichever is later? (With Regulation Crowdfunding: the deadline of the offering.) */
  first_ended?: DateText;
  /** On which date was the first offer made in the second round? (With Regulation A or Crowdfunding: the first post that tests interest, or the public filing if that came first. For an IPO: the first filing of the registration statement.) */
  second_began?: DateText;
  /** Was the first round over before the second began? */
  first_over?: YesNo;
  /** For every buyer in the round that may not be offered in public (the second one, if neither may): did the company either not reach them through a public offer, or already have a real relationship with them before that round began? */
  no_buyer_from_public?: YesNo;
  /** Looking at each round alone, does each one meet every condition of its exemption? */
  each_stands?: YesNo;
  /** Were the rounds split up as part of a plan to avoid registering with the SEC? */
  scheme?: YesNo;
  /** Was the first round one with public offers that was sold only to qualified institutional buyers and institutional accredited investors? */
  first_public_professional?: YesNo;
}

export interface TwoRoundsAnswers {
  /** the time between the two rounds */
  gap: number;
  /** the first day on which more than thirty days have passed */
  thirty_over: string;
  /** the buyers of the round without public offers must be looked at one by one */
  needs_look: boolean;
  /** a safe harbor keeps the two rounds apart */
  safe_harbor: boolean;
  /** the two rounds are looked at separately */
  apart: boolean;
}

/** Incentive stock options (United States). Leave out what is not known; never guess. */
export interface IsoFacts {
  /** Does the grant say that the option is an incentive stock option (ISO)? */
  called_iso?: YesNo;
  /** Is the person an employee of the company, its parent or its subsidiary on the day of the grant (not a contractor, an adviser or an outside director)? */
  is_employee?: YesNo;
  /** Is there an option plan that says how many shares it covers and which employees can get options, and did the shareholders approve it within 12 months before or after the board adopted it? */
  plan_approved?: YesNo;
  /** On which date was the plan adopted by the board or approved by the shareholders (the earlier of the two)? */
  plan_date?: DateText;
  /** On which date was the option granted (when the board fixed the person, the number of shares and the price, not the date of the offer letter)? */
  granted_on?: DateText;
  /** For how many years can the option be exercised under its terms? In years. */
  term_years?: Amount;
  /** What is the exercise price per share? */
  price?: Money;
  /** What was the fair market value of one share on the day of the grant? */
  value_at_grant?: Money;
  /** If the price turns out to be too low: did the company try in good faith to find the value (for example with an independent 409A valuation)? */
  good_faith?: YesNo;
  /** Do the terms say that the option cannot be passed on except by will or inheritance, and that only the person can exercise it while alive? */
  not_transferable?: YesNo;
  /** What percentage of the votes in the company, or in its parent or subsidiary if that is more, does the person hold on the day of the grant? (With the person's part of what a company, partnership, estate or trust holds; without options that are not exercised. What the family holds goes into family_votes.) In percent. */
  voting_share?: Amount;
  /** What percentage of the votes do the person's spouse, brothers and sisters (half ones too), parents, grandparents, children and grandchildren hold together, each with their part of what a company or trust holds? It counts as the person's own, also if they do not work for the company. (Not meant: uncles, cousins, in-laws.) In percent. */
  family_votes?: Amount;
  /** What are the shares worth, at their value on the day of the grant, that can be exercised under this option for the first time in the year in question? (If the option can be exercised before it vests, the whole grant counts in the year of the grant. Shares that open early, for example because the company is sold, count in that year.) */
  this_value?: Money;
  /** What are the shares worth, at grant value, that open up in the same calendar year under ISOs granted earlier by the company, its parent or its subsidiaries? ($0 if there are none. Count them also if they were exercised, sold or cancelled during that year.) */
  earlier_value?: Money;
  /** Was the person still an employee of the company, its parent or its subsidiary on the day of the exercise? (Somebody who went on only as a contractor or an adviser was not. In a file with the last day worked: yes only where that day is blank, or not before the day of the exercise.) */
  still_employed?: YesNo;
  /** If the employment has ended: on which date? (The last day as an employee, also if the person goes on as a contractor or an adviser.) */
  left_on?: DateText;
  /** Is the person totally and permanently disabled: unable to do any substantial paid work because of a condition that has lasted or will last at least a year or lead to death? */
  disabled?: YesNo;
  /** On which date was the option exercised? */
  exercised_on?: DateText;
  /** On which date are the shares sold or given away? (Not meant: a transfer to a spouse or in a divorce, a pledge, or an inheritance.) */
  sold_iso_on?: DateText;
  /** What were all the shares that are sold now worth on the day of the exercise? */
  value_at_exercise?: Money;
  /** What did the person pay to exercise, for all the shares that are sold now? */
  paid_for_shares?: Money;
  /** What did the person get for all the shares that are sold now? */
  sale_price?: Money;
  /** Was it an ordinary sale to somebody unrelated (not a gift, not a wash sale, not a sale to family)? */
  arms_length?: YesNo;
}

export interface IsoAnswers {
  /** the share of the votes that counts as the person's */
  counted_votes: number;
  /** the lowest exercise price at which the option can be an incentive stock option */
  lowest_price: number;
  /** the latest day until which the terms may let the option be exercised */
  last_option_day: string;
  /** the rule for large holders is met */
  ten_percent_ok: boolean;
  /** the exercise price is high enough */
  price_ok: boolean;
  /** the option can be an incentive stock option */
  qualifies: boolean;
  /** the room under the yearly limit that earlier options leave */
  room_left: number;
  /** the value of the shares that open up this year as incentive stock options */
  iso_part: number;
  /** the value of the shares that open up this year as nonstatutory options */
  other_part: number;
  /** the last day for an exercise that keeps the benefit after leaving */
  latest_exercise: string;
  /** the option was exercised in time */
  exercised_in_time: boolean;
  /** the exercise itself brings no ordinary income */
  tax_free_exercise: boolean;
  /** the shares were held long enough */
  held_long_enough: boolean;
  /** the first day for a sale that keeps the whole benefit */
  first_good_sale: string;
  /** the gain at exercise */
  spread: number;
  /** the gain in the sale */
  sale_gain: number;
  /** the part taxed like wages */
  wage_income: number;
  /** the day whose year has the income that is taxed like wages */
  pay_day: string;
}

/** Losses after a change of owners: section 382 (United States). Leave out what is not known; never guess. */
export interface LossLimitFacts {
  /** Take each holder of 5 percent or more (all smaller holders count together as one). For each, how many percentage points of the company's stock, by value and not by votes, do they own now more than at their lowest point in the last three years? (Start later if there was an earlier change of owners, or if all the losses began later.) Add up only the rises. What is the sum? In percent. */
  rise?: Amount;
  /** What was all the stock of the company worth just before the round or sale that brought the change (the pre-money value, preferred stock included, less what the company itself pays out to holders in the deal)? */
  old_value?: Money;
  /** How much capital was put into the company in the two years before the change that counts as made to raise this limit? (the law presumes it for all such capital; IRS guidance leaves out most ordinary funding) */
  recent_capital?: Money;
  /** If at least a third of the company's assets were held for investment: by how much do these assets exceed their share of the debts? ($0 otherwise) */
  idle_reduction?: Money;
  /** What was the long-term tax-exempt rate for the month of the change, in hundredths of a percent? (418 for 4.18 percent, the rate of December 2026. The IRS publishes it each month; it is already the highest of three months.) */
  rate?: Amount;
  /** How many days of the tax year of the change come after the day of the change itself? (for a change on June 30 of a calendar year: 184) */
  days_after?: Amount;
  /** Does the company go on with its old business (or keep using most of its assets) for two years after the change? */
  goes_on?: YesNo;
  /** How much net operating loss did the company have from before the change? (From years since 2018, with the part of the year of the change up to that day, less what later years have already used.) */
  old_losses?: Money;
  /** How much of the yearly limit was left unused in earlier years since the change, added up? ($0 in the first year; for a plan over several years it is limit_carried of the year before) */
  unused_limit?: Money;
  /** What is the taxable income of the year before losses are taken off? */
  income?: Money;
}

export interface LossLimitAnswers {
  /** the company has had an ownership change */
  changed: boolean;
  /** the value that counts */
  counted_value: number;
  /** the rate for a change in December 2026 in hundredths of a percent */
  december_rate: number;
  /** the limit that each year adds */
  new_limit: number;
  /** the limit for the part of the year of the change that comes after it */
  change_year_limit: number;
  /** the most of the older losses that the year can use under section 382 */
  year_limit: number;
  /** eighty percent of the income */
  income_room: number;
  /** the older losses up to that part of the income */
  losses_and_room: number;
  /** the older losses that the year can use */
  usable: number;
  /** the income that is taxed all the same */
  taxed_income: number;
  /** the older losses that are left for later years */
  losses_left: number;
  /** the unused limit that goes on to the next year */
  limit_carried: number;
}

/** The price of options and section 409A (United States). Leave out what is not known; never guess. */
export interface OptionPriceFacts {
  /** Is the option an incentive stock option (see the law iso), or one under an employee stock purchase plan of section 423? An option priced below the value of the share is not an incentive stock option, whatever the papers call it, unless the company tried in good faith to set the price at the value. */
  is_iso?: YesNo;
  /** What is the exercise price per share? (if it can fall later, or if dividends are paid out on exercise, which count as a cut of the price: the lowest it can become) */
  strike?: Money;
  /** What was one share of this class (usually common stock) worth on the day of the grant: the value from the valuation, if that is still good? (not the price that investors paid for preferred stock, and nothing taken off because the shares are unvested) */
  fair_value?: Money;
  /** Was the number of shares under the option fixed on the day of the grant? (vesting over time does no harm) */
  number_fixed?: YesNo;
  /** Does the option have any feature that puts income off beyond the exercise, such as a right to be paid or taxed later? (getting unvested shares on an early exercise, or paying the price with old shares, is no such feature) */
  extra_deferral?: YesNo;
  /** Is the option on common stock of the company the person works for, or of a parent that holds at least 50 percent of it through each link of the chain (20 percent with a real business reason)? Answer no for a subsidiary or sister company, preferred stock, and stock that must be sold back at a price other than its value (unvested shares aside). */
  own_stock?: YesNo;
  /** How was the value found? An independent appraiser's report (a 409A valuation) is the first option. A written report by another qualified person is the second, only for stock that is not traded and has no put or call right (a right of first refusal and the buyback of unvested shares aside). A formula counts only if it is used for every sale to the company or to a holder of more than 10 percent. Everything else is the last option. */
  method?: "an independent appraisal" | "a written report by a qualified person, for illiquid stock of a startup" | "a formula used for every sale of that stock" | "a guess of the board or the price of the last round";
  /** As of which date is the valuation? (the valuation date that the report names, not the day on which it was signed or delivered) */
  valued_on?: DateText;
  /** On which date was the grant approved in full, with the person, the number of shares and the price? (not the date of the offer letter or the first day of work) */
  option_granted_on?: DateText;
  /** Between the valuation and the day of the grant, did anything happen that may materially change the value: a term sheet, a new round, a large contract, a patent, a big lawsuit settled, an offer to buy the company? */
  big_news?: YesNo;
  /** Has the company (or a predecessor) run a material business for 10 years or more? */
  old_business?: YesNo;
  /** On the day of the grant, could one reasonably expect a change of control (also a sale of a large part of the assets) within 90 days or an IPO within 180 days? */
  deal_near?: YesNo;
  /** Does the person who did the valuation have significant experience, generally five years or more, in valuing businesses, financial accounting, investment banking, private equity, secured lending, or the company's own line of business? */
  qualified_valuer?: YesNo;
  /** If the rule was broken: how much is the vested part of the option worth above its price at the end of the year, less what was already taxed for it in earlier years? */
  income_included?: Money;
}

export interface OptionPriceAnswers {
  /** the valuation is too old */
  stale: boolean;
  /** the last day for a grant on this valuation if nothing material happens */
  valuation_until: string;
  /** the value is presumed to be right */
  presumed_right: boolean;
  /** the exercise price is at least the fair market value */
  strike_ok: boolean;
  /** the option is outside section 409A */
  outside_409a: boolean;
  /** the additional federal tax of the person who holds the option */
  extra_tax: number;
  /** the IRS must show that the valuation was grossly unreasonable */
  burden: boolean;
}

/** Golden parachute payments in a sale of the company (United States). Leave out what is not known; never guess. */
export interface ParachuteFacts {
  /** Did the person work for the company at any time in the 12 months up to the sale, as an employee, a director or a contractor? */
  works_for_it?: YesNo;
  /** At any time in the 12 months up to the sale, was the person an officer, a shareholder with more than 1 percent of the value, or among the best paid 1 percent of the employees (at most 250 people)? An officer is who has the powers of one, whatever the title, and at most 50 count (in a small company the greater of 3 people or 10 percent of the employees). For the 1 percent, count stock of close family and options that are vested or vest with the sale. */
  top_person?: YesNo;
  /** What did the company pay the person per year on average (Form W-2, box 1, or Form 1099) in the 5 tax years that ended before the sale? The year of the sale does not count. If they worked there for a shorter time, take that time only, and scale the pay of a part of a year, but not one-time bonuses, up to a full year. If they began in the year of the sale: their pay up to the sale, scaled in the same way, without what they get because of it. */
  base?: Money;
  /** What is everything worth that the person gets because of the sale, from the company or the buyer: bonus, severance (also for a dismissal within a year after it), benefits, and faster vesting? For shares that needed only more time at work, count vesting_counts, usually a small part of their value; count the whole value if they vest by the sale itself or by a goal. Leave out the price for shares and options already vested, and payments from a 401(k) or similar plan. */
  payments?: Money;
  /** How much of that is clearly fair pay for work after the sale, or for keeping to a non-compete that really limits the person and is likely to be enforced? ($0 if not shown; nothing of severance, and nothing of the part for faster vesting) */
  for_later_work?: Money;
  /** How much of that is clearly fair pay for work already done before the sale? ($0 if not shown; nothing of severance, and nothing of the part for faster vesting) */
  for_earlier_work?: Money;
  /** What are the shares or options worth at the sale that vest faster because of it, and needed only more time at work? (options: at least the value less the exercise price; leave out what vests by a goal; $0 if none) */
  vesting_value?: Money;
  /** How many full months earlier do they vest than without the sale? (work out each vesting date by itself, and do not count a month that is not complete) */
  months_early?: Amount;
  /** How much is gained by getting them earlier: their value, less that value discounted from the old vesting date to the sale at 120 percent of the applicable federal rate? */
  early_gain?: Money;
  /** Just before the sale, was any stock of the company, or of a company in its group, readily tradeable: on an exchange or regularly quoted by dealers? Answer yes also if a traded company holds stock of it that makes up a third or more of that holder's assets. */
  traded?: YesNo;
  /** What percentage of the voting power approved the payments? Leave the shares of those who get such payments, and of their close family, out of both numbers (unless nobody else holds votes); all other shares that may vote count, also those that did not vote. Options do not vote. In percent. */
  vote_share?: Amount;
  /** Did the vote decide whether the person could get or keep the money (did they give up the right to it first)? Answer no also if the sale itself depended on approval of the payments. */
  vote_binding?: YesNo;
  /** Before the vote, did all shareholders entitled to vote get adequate disclosure of all material facts: the event that triggers the payments, the total for each person, and a short description of each payment? */
  shareholders_told?: YesNo;
  /** Is the company a corporation formed in the United States that is not a bank with bad-debt reserves, an insurance company or a DISC (or former DISC)? */
  us_corporation?: YesNo;
  /** How many shareholders does the company have just before the sale (a family counts as one)? */
  shareholder_count?: Amount;
  /** Is every shareholder an individual, an estate, a permitted trust, a charity or a pension plan (so no venture fund, no company and no LLC with partners)? Shareholders who live abroad do no harm here. */
  only_people?: YesNo;
  /** Does the company have only one class of stock (no preferred stock)? Differences in voting rights alone make no second class. */
  one_class?: YesNo;
}

export interface ParachuteAnswers {
  /** the company could be an S corporation */
  could_be_s: boolean;
  /** the vote of the shareholders frees the payments */
  vote_works: boolean;
  /** the part of the faster vesting that counts */
  vesting_counts: number;
  /** the payments that count */
  counted_payments: number;
  /** three times the average pay */
  threshold: number;
  /** the payments are parachute payments */
  is_parachute: boolean;
  /** the part that is not in excess */
  greater_offset: number;
  /** the excess parachute payment */
  excess: number;
  /** the tax on the person */
  excise: number;
  /** the amount that the company cannot deduct */
  lost_deduction: number;
  /** what the person keeps before income tax */
  kept: number;
  /** the largest payment that brings no such tax */
  most_untaxed: number;
  /** the amount that would have to be cut from the payments to avoid the tax */
  to_cut: number;
  /** the person keeps more before income tax if the payments are cut */
  cut_pays: boolean;
}

/** Funds and SPVs without registration: sections 3(c)(1) and 3(c)(7) (United States). Leave out what is not known; never guess. */
export interface PrivateFundFacts {
  /** Does the fund tell investors that it pursues a venture capital strategy? (If it is established, for example by counsel, that the fund is a venture capital fund under this rule, give is_vc_fund as a fact and leave out the other facts about the fund itself.) */
  venture_strategy?: YesNo;
  /** How much capital had the investors paid in and still promised to the fund in all right after that purchase? (The rule looks at the moment of each purchase: what investors signed at a later closing does not count yet. With a list of closings, add up those until the day of the purchase.) */
  commitments?: Money;
  /** Right after its latest purchase of that kind, how much did the fund hold in anything other than shares got directly from private companies (convertible notes included, and what it got in exchange for such shares) and short-term cash: shares bought from other holders, tokens, stock of listed or reporting companies, plain loans, stakes in other funds? (At cost or at fair value, always the same way. Cash, money market funds and Treasuries of at most 60 days are short-term; longer ones count here.) */
  other_assets?: Money;
  /** How much does the fund borrow, owe or guarantee in all, guarantees for its portfolio companies included? */
  borrowed?: Money;
  /** For how many days does that borrowing run, without renewal? (leave out guarantees for its portfolio companies up to the value of its stake) In days. */
  borrowed_days?: Amount;
  /** Can investors ordinarily withdraw or redeem (as in a hedge fund)? */
  redeemable?: YesNo;
  /** Is the fund registered under the Investment Company Act, or has it chosen to be a business development company? */
  fund_registered?: YesNo;
  /** Is every client of the manager a venture capital fund in this sense? */
  all_venture?: YesNo;
  /** Does the manager advise only private funds (and no separate accounts for individuals or companies)? (A vehicle for a single deal that relies on section 3(c)(1) or 3(c)(7) is a private fund. With a main office abroad: look only at clients in the United States and at what is managed from there.) */
  only_private_funds?: YesNo;
  /** What are the regulatory assets under management of all its private funds together (value of the holdings plus uncalled commitments, without taking off debts)? (With a main office abroad: only what is managed from a place in the United States.) */
  fund_assets?: Money;
  /** Is the manager's main office in the United States? */
  us_office?: YesNo;
  /** Is the investor a person (and not a company, a fund or a trust)? */
  is_person?: YesNo;
  /** What did the investor alone earn in the last full year before the investment? */
  income_last?: Money;
  /** What did the investor alone earn in the year before that? */
  income_before?: Money;
  /** What did the investor and their spouse or partner earn together in the last full year? (the investor's own income if there is no partner) */
  joint_last?: Money;
  /** What did the two earn together in the year before that? */
  joint_before?: Money;
  /** Can the investor reasonably expect to reach that level of income again this year? */
  income_expected?: YesNo;
  /** What is everything worth that the investor owns, leaving out the home they live in? (A second home or a rented-out house counts. What a spouse, or a partner who lives with them like one, owns may be added, even if nothing is owned together and only one of them invests.) */
  assets?: Money;
  /** What does the investor owe, leaving out debts secured by the home? (with the debts of a spouse or partner whose property was added) */
  debts?: Money;
  /** What is the home worth that the investor lives in? ($0 if they own none) */
  home_value?: Money;
  /** How much debt is secured by the home today (mortgage, home equity loan)? */
  home_debt?: Money;
  /** How much debt was secured by the home 60 days before the investment? */
  home_debt_before?: Money;
  /** If that debt went up in the last 60 days, was it to buy the home? */
  home_debt_to_buy?: YesNo;
  /** Is the investor a director, an executive officer or a general partner of the company that sells the securities, or of its general partner? (An executive officer is the president, a vice president in charge of a main unit or function, or somebody else who makes policy; a title alone is not enough.) */
  insider?: YesNo;
  /** Does the investor hold a Series 7, Series 65 or Series 82 license in good standing? (An exam that was only passed is not a license. Others, such as Series 63 or 66, a CFA or a CPA, do not count.) */
  licensed?: YesNo;
  /** Is the seller a private fund, and is the investor one of the knowledgeable employees of the fund or of its manager: an executive officer, director, trustee, general partner or advisory board member, or an employee who has taken part in its investment work for at least 12 months (not clerical or administrative work)? */
  fund_employee?: YesNo;
  /** What kind of entity is the investor? Take the first that fits. (A small business investment company and a business development company belong to the first kind; a venture or hedge fund is a partnership or limited liability company; a business trust counts as a corporation.) */
  entity_kind?: "a bank, a broker-dealer, an insurer, a registered or exempt investment adviser, or a registered fund" | "a corporation, a partnership, a limited liability company or a charity" | "a trust" | "another kind of entity";
  /** What are the total assets of the entity? */
  entity_assets?: Money;
  /** How much does the entity own in investments? */
  entity_investments?: Money;
  /** Was the entity set up in order to buy these very securities? */
  formed_to_invest?: YesNo;
  /** Is every single equity owner of the entity an accredited investor? (If an owner is itself an entity, look through it to the people behind it. An ordinary trust has beneficiaries and no equity owners, so the answer for it is no.) */
  owners_accredited?: YesNo;
  /** Does somebody with enough knowledge of finance and business to judge the investment direct the purchase for the trust? */
  trust_directed?: YesNo;
  /** Does the company have good reason to believe that the investor is accredited (for example, from a careful questionnaire)? */
  believed?: YesNo;
  /** Does the entity (a fund, an SPV, a syndicate) mainly hold securities, or are more than 40 percent of its assets investment securities? Leave cash and government securities out of the sum, and do not count shares of majority-owned subsidiaries that are not funds as investment securities. Answer no if it mainly runs another business, itself or through wholly owned subsidiaries. */
  invests?: YesNo;
  /** How many owners of the fund or SPV count, holders of its longer-term notes included? Leave out knowledgeable employees of the fund or its manager, and companies that only such employees own. Whoever got an interest as a gift, by inheritance or in a divorce does not count; the person who gave it does, once, even if they kept nothing. (owner_kind and owner_counts settle this for one owner.) */
  direct_owners?: Amount;
  /** How many of these owners are themselves funds (3(c)(1) or 3(c)(7) funds, SPVs, registered investment companies) that hold 10 percent or more of the voting interests? (0 if none; a smaller fund, or a company with a business of its own, is one owner) */
  large_fund_owners?: Amount;
  /** How many owners do those funds have themselves, all together, counted in the same way? (0 if there is no such fund) */
  owners_behind?: Amount;
  /** Is every owner a qualified purchaser? Treat as one: a knowledgeable employee of the fund or its manager, a company that only such employees own, and whoever got the interest from a qualified purchaser as a gift, by inheritance or in a divorce. Being accredited is not enough. */
  all_qualified?: YesNo;
  /** Is the fund making a public offering of its interests? (an offering that keeps to Rule 506 is not a public offering) */
  fund_offered_publicly?: YesNo;
  /** For one owner: what kind of owner is it? (a knowledgeable employee is an executive, a director, a trustee, a general partner or an advisory board member of the fund or its manager, or somebody on its staff who has taken part in its investing for at least 12 months, similar work elsewhere included; not office staff) */
  owner_kind?: "a knowledgeable employee of the fund or its manager when they got the interest" | "a company that only knowledgeable employees own" | "somebody who got the interest as a gift, by inheritance or in a divorce" | "any other person or company";
  /** On which day do you want to know it? (the size of a small venture fund went from $10,000,000 to $12,000,000 on September 30, 2024) If it is already settled that the fund is a venture capital fund, for example because counsel confirmed it, give is_vc_fund = yes and leave out strategy, other assets, borrowing and redemption. */
  fund_day?: DateText;
  /** How much does the investor own in investments: stocks, bonds, fund interests, investment property, cash held to invest (not the home and not a business they run)? */
  person_investments?: Money;
  /** What form does the investor have? A family company is owned by two or more close relatives (siblings, spouses, former spouses, descendants), their spouses and estates, or trusts and charities for them. A trust that does not fit the third option, and any other company, is the last one. */
  investor_form?: "a person, alone or with a spouse" | "a company of one family" | "a trust not formed for this purchase whose trustee and donors are all qualified" | "another company that invests for itself or for qualified purchasers";
}

export interface PrivateFundAnswers {
  /** the room for other assets */
  basket: number;
  /** the most that the fund may borrow */
  leverage_room: number;
  /** the money that can still go into other assets */
  basket_left: number;
  /** the money that the fund can still borrow */
  borrowing_left: number;
  /** the fund is a venture capital fund */
  is_vc_fund: boolean;
  /** the adviser need not register with the SEC */
  adviser_exempt: boolean;
  /** the adviser must still file reports as an exempt adviser */
  must_report: boolean;
  /** the debt on the home above its value */
  home_debt_above: number;
  /** the debt on the home up to its value */
  home_debt_now_inside: number;
  /** the debt on the home up to its value sixty days earlier */
  home_debt_before_inside: number;
  /** the recent debt on the home that counts */
  home_debt_new: number;
  /** the net worth of the investor for this rule */
  net_worth: number;
  /** the investor is accredited */
  accredited: boolean;
  /** the net worth that is missing to the line of $1,000,000 */
  worth_missing: number;
  /** the company may count the investor as accredited */
  counts_as_accredited: boolean;
  /** the entity would be an investment company */
  looks_like_fund: boolean;
  /** the number of owners that count */
  owner_count: number;
  /** this owner counts toward the limit */
  owner_counts: boolean;
  /** the most money that a small venture capital fund may have */
  small_fund_line: number;
  /** the fund is a small venture capital fund */
  small_vc_fund: boolean;
  /** the most owners that the fund may have */
  owner_limit: number;
  /** the owners that the fund can still take */
  owners_left: number;
  /** the fund need not register as an investment company */
  fund_exempt: boolean;
  /** the investor is a qualified purchaser */
  qualified_purchaser: boolean;
}

/** Moving gain from one startup into another: section 1045 (United States). Leave out what is not known; never guess. */
export interface QsbsRolloverFacts {
  /** Is the seller of the stock a corporation? */
  is_corporation?: YesNo;
  /** On which date was the stock acquired? (options: the day of the exercise; unvested founder stock: the day it was received if an 83(b) election was made, and the day it vested if not; stock from converted preferred stock: the day the preferred stock was acquired; a gift or an inheritance: the day the giver acquired it) */
  acquired?: DateText;
  /** On which date is the stock sold? */
  sold?: DateText;
  /** Did the seller get the stock from the company itself, for money, other property or work (or by gift or inheritance from somebody who did)? Buying from a founder or another holder is no; giving other stock for it is no, unless qualified stock of the same company was converted. */
  original?: YesNo;
  /** What is the gain from the sale: the price less what the stock cost? */
  gain?: Money;
  /** What did the stock that is sold cost originally? (for property put into the company: its value at that time; for stock got for work or through an option: the price paid plus the amount taxed as income; money added later without new stock does not count) */
  cost?: Money;
  /** How much gain on stock of this same company did this rule already cover in earlier years? (count all of the covered gain, also when only 50 or 75 percent of it was free of tax; of a joint return, each spouse counts half) */
  used_before?: Money;
  /** If the stock was acquired after July 4, 2025: how much gain on stock of this company acquired on or before that day is left out in the same tax year? */
  used_same_year?: Money;
  /** Did the gain on newer stock of this company already go over the dollar limit in an earlier year? */
  limit_was_reached?: YesNo;
  /** Is the seller married and filing a separate return? */
  files_separately?: YesNo;
  /** If the sale is in 2028 or later: what dollar limit has the IRS published for that year? (it was $15,480,000 for 2027 and rises with prices; leave this out if it is not published yet) */
  limit_published?: Money;
  /** If the stock was issued in 2028 or later: what limit on gross assets has the IRS published for that year? (it was $77,390,000 for 2027; leave this out if it is not published yet) */
  assets_published?: Money;
  /** Is the company a U.S. corporation taxed as a C corporation, and was it one during substantially all the time the stock was held? An LLC taxed as a partnership, an S corporation, a REIT, a mutual fund, a REMIC, a cooperative and a DISC are not; a time as an LLC before the stock was issued does no harm. */
  c_corporation?: YesNo;
  /** What was the highest amount of cash plus the tax basis of other property (for property put in for stock: its value on that day) that the company, its predecessors and its group (parents and subsidiaries held by more than 50 percent) ever had at one time, up to and right after the issue of this stock, with the money raised in it? (neither the valuation nor the sum of all rounds) */
  gross_assets?: Money;
  /** What does the company itself do for its customers? A company that sells software or goods to doctors, lawyers or banks is in the first option; one that provides the medical, legal or financial service itself is not. */
  field?: "software, hardware, biotech, manufacturing, retail or another field that the law does not exclude" | "health, law, engineering, architecture, accounting, actuarial science, performing arts, consulting, athletics, financial services or brokerage" | "a business whose main asset is the reputation or skill of its people" | "banking, insurance, financing, leasing, investing or the like" | "farming, oil, gas or mining" | "a hotel, a motel, a restaurant or the like";
  /** During nearly all the time the stock was held, what percentage of the value of the company's assets was used in running the business (counting research for a future business, and cash it needs or will spend within 2 years on research or growth; after the first 2 years that cash can make up at most half of all assets)? In percent. */
  active_share?: Amount;
  /** Is more than 10 percent of the assets real estate that the business does not use (rented out or held to trade), or is more than 10 percent, after debts, stock or securities of companies that are not subsidiaries? Each is measured by itself; money kept as working capital or for research and growth within 2 years does not count. */
  idle_property?: YesNo;
  /** In the two years before and the two years after the stock was issued: did the company buy stock from the seller or a related person for more than $10,000 and more than 2 percent of what they held? (not counting stock bought back because an employee or director stopped working, or after death, disability or divorce; for a contractor who stops there is no exception) */
  bought_back_own?: YesNo;
  /** In the year before and the year after the issue: what percentage of the value of all its stock did the company buy back, from anybody, all purchases added up and measured against the value at the start of these two years? (0 if it paid at most $10,000 or bought at most 2 percent; not counting stock bought back because an employee or director, but not a contractor, stopped working, or after death, disability or divorce) In percent. */
  buyback_share?: Amount;
  /** What did the seller get for the stock: the whole price, not only the gain? */
  proceeds?: Money;
  /** How much did the seller pay for new qualified small business stock? Count only purchases from the day of the sale to the 59th day after it, not earlier or later ones, no gifts, and no cost already used for the rollover of another sale. */
  new_cost?: Money;
  /** On which date was the new stock bought (the last purchase that should count)? */
  new_bought_on?: DateText;
  /** Does the seller elect the rollover in the tax return for the year of the sale? */
  chosen?: YesNo;
  /** Is the new company a qualified small business that is active for at least the first 6 months after the purchase? */
  new_active?: YesNo;
  /** How much of the gain counts as ordinary income (for example, wages on a disqualifying sale)? ($0 in most cases) */
  ordinary_part?: Money;
}

export interface QsbsRolloverAnswers {
  /** the newer rules for stock acquired after July 4, 2025 apply */
  newer: boolean;
  /** the most gross assets that the company could have */
  assets_limit: number;
  /** the company was small enough when it issued the stock */
  small_enough: boolean;
  /** the business is of a kind that qualifies */
  good_field: boolean;
  /** the company used its assets in an active business */
  active: boolean;
  /** the stock is qualified small business stock */
  qualified: boolean;
  /** the first step of the exclusion is reached */
  fifty: boolean;
  /** the second step of the exclusion is reached */
  seventy_five: boolean;
  /** the whole gain can be left out */
  full: boolean;
  /** the first day for a sale with a part of the gain free of tax */
  first_free_sale: string;
  /** the first day for a sale with the whole gain free of tax up to the limit */
  full_free_sale: string;
  /** the full dollar limit for newer stock in the year of the sale */
  full_limit: number;
  /** half of that limit */
  half_limit: number;
  /** the dollar limit for this company in this year */
  dollar_limit: number;
  /** the most gain that the rule can cover */
  eligible_limit: number;
  /** the most gain that the rule can cover if the stock is sold over several years */
  spread_limit: number;
  /** the gain that the rule covers */
  covered_gain: number;
  /** the gain that is free of federal income tax */
  tax_free: number;
  /** the gain that is taxed */
  taxed: number;
  /** the last day to buy the new stock */
  last_day: string;
  /** the gain can be moved into the new stock */
  can_roll: boolean;
  /** the part of the price that is not put into new stock */
  not_reinvested: number;
  /** the gain that must be reported now */
  gain_now: number;
  /** the gain that is put off */
  gain_moved: number;
  /** the tax basis of the new stock */
  new_basis: number;
}

/** Qualified small business stock: tax-free gain under section 1202 (United States). Leave out what is not known; never guess. */
export interface QsbsFacts {
  /** Is the seller of the stock a corporation? */
  is_corporation?: YesNo;
  /** On which date was the stock acquired? (options: the day of the exercise; unvested founder stock: the day it was received if an 83(b) election was made, and the day it vested if not; stock from converted preferred stock: the day the preferred stock was acquired; a gift or an inheritance: the day the giver acquired it) */
  acquired?: DateText;
  /** On which date is the stock sold? */
  sold?: DateText;
  /** Did the seller get the stock from the company itself, for money, other property or work (or by gift or inheritance from somebody who did)? Buying from a founder or another holder is no; giving other stock for it is no, unless qualified stock of the same company was converted. */
  original?: YesNo;
  /** What is the gain from the sale: the price less what the stock cost? */
  gain?: Money;
  /** What did the stock that is sold cost originally? (for property put into the company: its value at that time; for stock got for work or through an option: the price paid plus the amount taxed as income; money added later without new stock does not count) */
  cost?: Money;
  /** How much gain on stock of this same company did this rule already cover in earlier years? (count all of the covered gain, also when only 50 or 75 percent of it was free of tax; of a joint return, each spouse counts half) */
  used_before?: Money;
  /** If the stock was acquired after July 4, 2025: how much gain on stock of this company acquired on or before that day is left out in the same tax year? */
  used_same_year?: Money;
  /** Did the gain on newer stock of this company already go over the dollar limit in an earlier year? */
  limit_was_reached?: YesNo;
  /** Is the seller married and filing a separate return? */
  files_separately?: YesNo;
  /** If the sale is in 2028 or later: what dollar limit has the IRS published for that year? (it was $15,480,000 for 2027 and rises with prices; leave this out if it is not published yet) */
  limit_published?: Money;
  /** If the stock was issued in 2028 or later: what limit on gross assets has the IRS published for that year? (it was $77,390,000 for 2027; leave this out if it is not published yet) */
  assets_published?: Money;
  /** Is the company a U.S. corporation taxed as a C corporation, and was it one during substantially all the time the stock was held? An LLC taxed as a partnership, an S corporation, a REIT, a mutual fund, a REMIC, a cooperative and a DISC are not; a time as an LLC before the stock was issued does no harm. */
  c_corporation?: YesNo;
  /** What was the highest amount of cash plus the tax basis of other property (for property put in for stock: its value on that day) that the company, its predecessors and its group (parents and subsidiaries held by more than 50 percent) ever had at one time, up to and right after the issue of this stock, with the money raised in it? (neither the valuation nor the sum of all rounds) */
  gross_assets?: Money;
  /** What does the company itself do for its customers? A company that sells software or goods to doctors, lawyers or banks is in the first option; one that provides the medical, legal or financial service itself is not. */
  field?: "software, hardware, biotech, manufacturing, retail or another field that the law does not exclude" | "health, law, engineering, architecture, accounting, actuarial science, performing arts, consulting, athletics, financial services or brokerage" | "a business whose main asset is the reputation or skill of its people" | "banking, insurance, financing, leasing, investing or the like" | "farming, oil, gas or mining" | "a hotel, a motel, a restaurant or the like";
  /** During nearly all the time the stock was held, what percentage of the value of the company's assets was used in running the business (counting research for a future business, and cash it needs or will spend within 2 years on research or growth; after the first 2 years that cash can make up at most half of all assets)? In percent. */
  active_share?: Amount;
  /** Is more than 10 percent of the assets real estate that the business does not use (rented out or held to trade), or is more than 10 percent, after debts, stock or securities of companies that are not subsidiaries? Each is measured by itself; money kept as working capital or for research and growth within 2 years does not count. */
  idle_property?: YesNo;
  /** In the two years before and the two years after the stock was issued: did the company buy stock from the seller or a related person for more than $10,000 and more than 2 percent of what they held? (not counting stock bought back because an employee or director stopped working, or after death, disability or divorce; for a contractor who stops there is no exception) */
  bought_back_own?: YesNo;
  /** In the year before and the year after the issue: what percentage of the value of all its stock did the company buy back, from anybody, all purchases added up and measured against the value at the start of these two years? (0 if it paid at most $10,000 or bought at most 2 percent; not counting stock bought back because an employee or director, but not a contractor, stopped working, or after death, disability or divorce) In percent. */
  buyback_share?: Amount;
}

export interface QsbsAnswers {
  /** the newer rules for stock acquired after July 4, 2025 apply */
  newer: boolean;
  /** the most gross assets that the company could have */
  assets_limit: number;
  /** the company was small enough when it issued the stock */
  small_enough: boolean;
  /** the business is of a kind that qualifies */
  good_field: boolean;
  /** the company used its assets in an active business */
  active: boolean;
  /** the stock is qualified small business stock */
  qualified: boolean;
  /** the first step of the exclusion is reached */
  fifty: boolean;
  /** the second step of the exclusion is reached */
  seventy_five: boolean;
  /** the whole gain can be left out */
  full: boolean;
  /** the first day for a sale with a part of the gain free of tax */
  first_free_sale: string;
  /** the first day for a sale with the whole gain free of tax up to the limit */
  full_free_sale: string;
  /** the full dollar limit for newer stock in the year of the sale */
  full_limit: number;
  /** half of that limit */
  half_limit: number;
  /** the dollar limit for this company in this year */
  dollar_limit: number;
  /** the most gain that the rule can cover */
  eligible_limit: number;
  /** the most gain that the rule can cover if the stock is sold over several years */
  spread_limit: number;
  /** the gain that the rule covers */
  covered_gain: number;
  /** the gain that is free of federal income tax */
  tax_free: number;
  /** the gain that is taxed */
  taxed: number;
}

/** Research and software costs: what can be deducted (United States). Leave out what is not known; never guess. */
export interface ResearchCostsFacts {
  /** On which date did the company's tax year begin? */
  year_begins?: DateText;
  /** What did the company take in during the year? */
  receipts?: Money;
  /** What did the company spend on everything other than research and software development (rent, sales, administration)? */
  other_costs?: Money;
  /** What did research and software development done in the United States (Puerto Rico and the other possessions included) cost, engineers' pay included? It counts where the work is done, not where the contractor or the company has its seat. Developing any software counts; of land, buildings and equipment only the yearly depreciation counts. */
  domestic_costs?: Money;
  /** What did research and software development done outside the United States cost, employees and contractors included? (also when a U.S. firm is paid for work that its people do abroad) */
  foreign_costs?: Money;
  /** Does the company elect to spread its U.S. research costs over 60 months instead of deducting them at once? */
  spread_domestic?: YesNo;
  /** If it spreads them over 60 months: how many months of this year count, from the month in which the research was first of use? */
  months_used?: Amount;
  /** How much U.S. research cost from tax years 2022 to 2024 was still on the books and not deducted when the first tax year after 2024 began? (the same amount in the second year; $0 if the returns of those years were amended to deduct it) */
  old_unamortized?: Money;
  /** What did the company choose for those older costs? */
  catch_up?: "all in the first year after 2024" | "half in each of the first two years after 2024" | "go on as before";
  /** If it goes on as before: how much of those older costs does this year bring under the old schedule (the law research_spread works that out from the costs of each year)? */
  go_on_amount?: Money;
  /** Is this the first tax year that began after December 31, 2024? */
  is_first_year?: YesNo;
  /** Is this the second such year? */
  is_second_year?: YesNo;
  /** How much net operating loss (from years after 2017) does the company carry into this year, as far as no other limit applies? */
  carried_losses?: Money;
  /** What were the company's average yearly gross receipts, less returns, in the three tax years before this one? Companies under common control count together, and so does a predecessor; if it is younger than three years, take only the years it existed, and scale a short year up to 12 months. */
  average_receipts?: Money;
}

export interface ResearchCostsAnswers {
  /** the deduction for domestic research */
  domestic_deduction: number;
  /** the deduction for foreign research in the year in which it is paid */
  foreign_deduction: number;
  /** the deduction for older domestic costs */
  older_deduction: number;
  /** what is left in cash before tax */
  cash_result: number;
  /** the taxable income before older losses */
  income_before_losses: number;
  /** the taxable income if it is above zero */
  positive_income: number;
  /** the most of the income that older losses can cover */
  loss_room: number;
  /** the older losses used this year */
  losses_used: number;
  /** the taxable income */
  taxable_income: number;
  /** the average receipts up to which a company meets the receipts test */
  receipts_line: number;
  /** the company meets the receipts test of the year */
  small_taxpayer: boolean;
}

/** The research credit, and payroll tax for startups (United States). Leave out what is not known; never guess. */
export interface ResearchCreditFacts {
  /** On which date did the company's tax year begin? */
  year_begins?: DateText;
  /** What did the company pay in wages (Form W-2, box 1) for people who did, directly supervised or directly supported qualified research in the United States? Count only the part of their time spent on it, but the whole wage of somebody who spent at least 80 percent on it. Qualified research is experimenting to make a product, process or software new or better in function; not work after commercial production began, adapting to one customer, copying, routine tests, market research, style, or work that a customer or a grant pays for, and mostly not software for internal use. */
  wages?: Money;
  /** What did it spend on supplies used in that research, and on cloud computers rented for it? (no equipment, land or buildings) */
  supplies?: Money;
  /** What did it pay to contractors and firms for such research done in the United States (without your employees)? Give the full amount: the law itself counts only 65 percent of it. */
  contractors?: Money;
  /** What were the qualified research costs of the three tax years before this one, all together (the sum, not the average; payments to contractors at 65 percent)? */
  spent_before?: Money;
  /** Was there any year among the last three without qualified research costs (also because the company did not exist yet)? */
  gap_year?: YesNo;
  /** What were the company's average yearly gross receipts in the four tax years before this one? */
  average_receipts_4?: Money;
  /** Is this one of the company's first five tax years with qualified research costs? (years without such costs do not count) */
  early_years?: YesNo;
  /** Does the company choose the simplified method (Form 6765, section B)? */
  simple_method?: YesNo;
  /** Does the company elect the reduced credit of section 280C(c) on its return (on time; it cannot be taken back)? The credit is then smaller by the corporate tax rate, 21 percent, and the deduction for research costs is not cut. */
  lower_credit?: YesNo;
  /** What are the company's gross receipts for this tax year? (interest from the bank counts too, and so do the receipts of companies under common control) */
  receipts_year?: Money;
  /** Did the company have any gross receipts, even a little interest, in a tax year before the five-year period that ends with this year? (for tax year 2026: in 2021 or earlier) */
  receipts_long_ago?: YesNo;
  /** In how many earlier years did the company, or one that counts as one with it, already use the credit against payroll tax? */
  elections_before?: Amount;
  /** Is the company a C corporation? */
  is_corporation_c?: YesNo;
  /** How much of the credit is left after the income tax of this year (all of it if the company owes no income tax)? */
  credit_unused?: Money;
}

export interface ResearchCreditAnswers {
  /** the part of the payments to outsiders that counts */
  contract_part: number;
  /** the qualified research costs */
  qualified_costs: number;
  /** half of the costs of the year */
  half_of_costs: number;
  /** three percent of the average receipts */
  receipts_base: number;
  /** the base amount */
  base_amount: number;
  /** the costs above the base amount */
  regular_excess: number;
  /** the credit by the regular method */
  regular_credit: number;
  /** half of the average costs of the three years before */
  simple_base: number;
  /** the costs above that half */
  simple_excess: number;
  /** the credit by the simplified method */
  simple_credit: number;
  /** the research credit before the choice of a lower one */
  whole_credit: number;
  /** the part of the credit that the choice of the lower one costs */
  credit_given_up: number;
  /** the research credit */
  credit: number;
  /** the research costs that cannot be deducted because of the credit in tax years from 2025 on */
  deduction_cut: number;
  /** the company may use the credit against payroll tax */
  may_offset: boolean;
  /** the credit that is left after income tax */
  credit_left: number;
  /** the most credit that can be used against payroll tax in a year */
  offset_cap: number;
  /** the credit that can be used against payroll tax */
  payroll_offset: number;
}

/** Research and software costs of one year: what they bring this year and what is left (United States). Leave out what is not known; never guess. */
export interface ResearchSpreadFacts {
  /** How much research and software development cost was paid or incurred in that one tax year? Take the United States and foreign countries apart, and each year by itself. */
  cost?: Money;
  /** Was the work done outside the United States? Puerto Rico and the other U.S. possessions count as the United States: no. */
  abroad?: YesNo;
  /** In which tax year was it paid or incurred? Give the calendar year in which that tax year began, such as 2023. */
  cost_year?: Amount;
  /** For which tax year is the deduction asked? Give the calendar year in which it begins, such as 2026. */
  tax_year?: Amount;
  /** What did the company choose in 2025 for its U.S. costs of 2022 to 2024? If it chose nothing or the cost is from another year or from abroad, take the first. */
  old_choice?: "nothing was chosen, they go on over five years" | "the rest was deducted in the first tax year after 2024" | "the rest was deducted in halves in the first two tax years after 2024" | "the old returns were amended to deduct them at once";
  /** Did the company elect to spread its U.S. costs from 2025 on over 60 months or more, or over ten years? If nobody chose that: no. */
  spread_chosen?: YesNo;
}

export interface ResearchSpreadAnswers {
  /** the years since the cost was paid */
  spread_age: number;
  /** it is a U.S. cost of 2022 to 2024 */
  older_domestic: boolean;
  /** the part of this cost that is deducted in the tax year */
  spread_deduction: number;
  /** what is left of this cost to deduct after the tax year */
  spread_left: number;
}

/** Reselling restricted stock under Rule 144 (United States). Leave out what is not known; never guess. */
export interface ResaleFacts {
  /** Is the seller an affiliate of the company, or were they one in the last three months (a director, an executive officer or a large holder usually is)? */
  affiliate?: YesNo;
  /** Has the company been subject to SEC reporting for at least 90 days (that is, is it public)? */
  reporting?: YesNo;
  /** Has the company filed all its reports of the last 12 months, with their interactive data files (Form 8-K aside)? (for a company that does not report: is the information for dealers under Rule 15c2-11 public?) */
  reports_complete?: YesNo;
  /** Is the company, or was it ever, a shell: no or nominal operations, and no or nominal assets other than cash (for example before a SPAC merger)? A startup that really runs a business is not one, however small. */
  shell?: YesNo;
  /** If it was a shell: has it stopped being one, does it report and has it filed all reports of 12 months, and has a year passed since it filed Form 10 information? */
  shell_cured?: YesNo;
  /** How did the seller get the shares? A warrant exercised for cash counts as the first option; shares from a stock split or dividend as the second; an employee option is the last one, also when exercised without cash. */
  how_got?: "bought or granted as stock" | "converted from other securities of the company with nothing added, such as a SAFE, a note or preferred stock" | "a cashless exercise of a warrant that was bought" | "an exercise of an employee option";
  /** On which date were the shares acquired from the company and fully paid (for an option: exercised and paid)? If the seller bought them from another holder: the last date on which the company or an affiliate of it (a director, an executive officer, a controlling holder) sold them; the time of outside holders since then counts. */
  paid_on?: DateText;
  /** On which date was the original security (the note, the SAFE, the preferred stock or the warrant) bought and fully paid? */
  first_paid_on?: DateText;
  /** On which date does the seller want to sell? */
  resale_on?: DateText;
  /** How many shares of the class does the seller want to sell, counting those sold in the last three months? Add sales by a spouse or relatives in the same home, by trusts, estates and companies in which they hold 10 percent or more or that they manage as trustee, and by people to whom the seller gave shares in the last six months (one year if the company does not report). Leave out shares sold under a registration statement, under Regulation A, abroad under Regulation S, or privately. */
  selling?: Amount;
  /** How many shares of the class are outstanding, by the company's latest published report? */
  outstanding?: Amount;
  /** How many shares of the class were traded per week on average in the four calendar weeks before Form 144 is filed, or before the order if none is needed (0 if it is not listed)? */
  weekly_volume?: Amount;
  /** How many shares of the class did the seller, with the relatives, trusts, companies and recipients of gifts that count with them, already sell in the three months before the day of the sale (0 if none)? */
  sold_before?: Amount;
  /** What is the total price of those shares, those of the last three months included? */
  price_of_all?: Money;
  /** Is the sale made in an ordinary broker's trade, with a market maker or as a riskless principal trade, without looking for buyers and without paying anybody more than the usual commission? */
  proper_manner?: YesNo;
  /** Has the seller filed Form 144, at the latest when the order is placed? */
  form_144?: YesNo;
}

export interface ResaleAnswers {
  /** the date from which the time of holding counts */
  held_from: string;
  /** the first day on which the time of holding is long enough */
  first_day: string;
  /** the condition on public information is met */
  information_ok: boolean;
  /** one percent of the class */
  one_percent: number;
  /** the most shares that an affiliate may sell in three months */
  volume_limit: number;
  /** the shares that an affiliate may still sell now */
  shares_left: number;
  /** the history of the company as a shell does not stop the sale */
  shell_ok: boolean;
  /** Form 144 is needed */
  form_144_needed: boolean;
  /** the seller must file Form 144 */
  file_144: Verdict;
  /** Rule 144 covers the sale */
  may_sell: boolean;
}

/** Small offerings under Rule 504 (United States). Leave out what is not known; never guess. */
export interface SmallOfferingFacts {
  /** Does the company rely on Rule 504, Rule 506(b) or Rule 506(c) for the round? (Most SAFE and priced rounds do. Regulation Crowdfunding, Regulation A, Regulation S, Rule 701 and section 4(a)(2) alone are not meant.) */
  uses_reg_d?: YesNo;
  /** On which date was the first investor bound to invest (the first signed SAFE, note or purchase agreement, even if the money arrives later or the round closes later)? */
  first_sale?: DateText;
  /** Is the filing day (the 15th day, or the Monday after it if that is a weekend) a federal holiday? */
  due_day_holiday?: YesNo;
  /** What is the date today? */
  today?: DateText;
  /** Has the company filed Form D for this round? */
  form_filed?: YesNo;
  /** On which date was it filed? */
  form_filed_on?: DateText;
  /** Is the company still selling in the same offering? */
  still_selling?: YesNo;
  /** On which date was the last Form D or amendment for this offering filed? */
  last_notice_on?: DateText;
  /** Has an amendment been filed since the change? */
  amended?: YesNo;
  /** Is there a material mistake in the Form D that was filed? */
  mistake?: YesNo;
  /** What total offering amount does the last filing give? */
  amount_filed?: Money;
  /** What is the total offering amount now? */
  amount_now?: Money;
  /** Has anything else in the notice changed, for example a new director, executive officer or promoter, or the exemption claimed? These changes do not count: addresses and roles of people already named, States of solicitation, revenues, the amount sold or left, the number of investors (unless more than 35 are now not accredited), a minimum investment that went up or fell by at most 10 percent, and commissions or payments to insiders that fell or rose by at most 10 percent. */
  other_change?: YesNo;
  /** Has a court ever enjoined the company, a predecessor or an affiliate for failing to file Form D? */
  enjoined?: YesNo;
  /** Has the SEC decided, for good cause, that the exemption need not be denied? */
  sec_relief?: YesNo;
  /** How much does the company get in this offering in all: cash, and the value of property, services, notes and cancelled debt? */
  this_offering?: Money;
  /** How much did the company sell under Rule 504, or in breach of the registration rule, in the 12 months before this offering began and during it? (sales under Rule 506, Rule 701 or Regulation Crowdfunding do not count) */
  counted_before?: Money;
  /** Does the company have to file reports with the SEC under the Exchange Act? */
  reports_to_sec?: YesNo;
  /** Is the company an investment company under the Investment Company Act? (a fund that relies on section 3(c)(1) or 3(c)(7) is not) */
  is_fund?: YesNo;
  /** Is the company a shell: no specific plan, or only a plan to merge with some company not yet named? */
  no_plan?: YesNo;
  /** Is anybody who counts disqualified for a past securities conviction or order? Count the company, predecessors and affiliated issuers, directors, executive officers and other officers who take part, general partners and managing members, holders of 20 percent of the votes, promoters, paid finders, and a fund's manager. (work it out with the law bad_actor) */
  bad_actor_present?: YesNo;
  /** Is the offering made in public (posts, ads, press, open web pages, open events)? Filing Form D is not public, and neither is a demo day that keeps the limits of Rule 148. */
  offered_publicly?: YesNo;
  /** Did the company ask the investors whether they buy for themselves, tell them in writing that resale is restricted, and put a legend on the securities? */
  resale_care?: YesNo;
  /** How does the offering follow State law? */
  state_way?: "registered in every State of sale, with a disclosure document delivered before the sale" | "registered in at least one State, with that document delivered to every buyer before the sale, also in States without such a procedure" | "a State exemption that allows public offers, with sales to accredited investors only" | "none of these";
}

export interface SmallOfferingAnswers {
  /** the fifteenth day after the first sale */
  fifteenth_day: string;
  /** the number of days from Monday January 5, 1970 to the fifteenth day */
  days_since_monday: number;
  /** the number of whole weeks in those days */
  whole_weeks: number;
  /** the place of the fifteenth day in its week with Monday as 0 */
  weekday: number;
  /** the first weekday on or after the fifteenth day */
  filing_day: string;
  /** the last day for Form D */
  form_due: string;
  /** the company must file Form D */
  file_form_d: Verdict;
  /** the last day for the yearly amendment */
  next_year_due: string;
  /** the company must renew Form D within a year of the last filing */
  renew_form_d: Verdict;
  /** something in Form D must be corrected or reported */
  change_counts: boolean;
  /** the company must amend Form D as soon as practicable */
  amend_form_d: Verdict;
  /** the filing rule closes Rules 504 and 506 to the company */
  barred_for_filing: boolean;
  /** the most that a company may raise under Rule 504 in twelve months */
  cap_504: number;
  /** the amount that Rule 504 still allows */
  limit_left: number;
  /** the offering may be made in public */
  may_go_public: boolean;
  /** the company may use Rule 504 */
  company_fits: boolean;
  /** the offering is exempt under Rule 504 */
  exempt_504: boolean;
  /** the buyers may resell without the limits of Regulation D */
  resale_free: boolean;
}

/** Raising a private round under Rule 506 (United States). Leave out what is not known; never guess. */
export interface PrivateRoundFacts {
  /** Does the company rely on Rule 504, Rule 506(b) or Rule 506(c) for the round? (Most SAFE and priced rounds do. Regulation Crowdfunding, Regulation A, Regulation S, Rule 701 and section 4(a)(2) alone are not meant.) */
  uses_reg_d?: YesNo;
  /** On which date was the first investor bound to invest (the first signed SAFE, note or purchase agreement, even if the money arrives later or the round closes later)? */
  first_sale?: DateText;
  /** Is the filing day (the 15th day, or the Monday after it if that is a weekend) a federal holiday? */
  due_day_holiday?: YesNo;
  /** What is the date today? */
  today?: DateText;
  /** Has the company filed Form D for this round? */
  form_filed?: YesNo;
  /** On which date was it filed? */
  form_filed_on?: DateText;
  /** Is the company still selling in the same offering? */
  still_selling?: YesNo;
  /** On which date was the last Form D or amendment for this offering filed? */
  last_notice_on?: DateText;
  /** Has an amendment been filed since the change? */
  amended?: YesNo;
  /** Is there a material mistake in the Form D that was filed? */
  mistake?: YesNo;
  /** What total offering amount does the last filing give? */
  amount_filed?: Money;
  /** What is the total offering amount now? */
  amount_now?: Money;
  /** Has anything else in the notice changed, for example a new director, executive officer or promoter, or the exemption claimed? These changes do not count: addresses and roles of people already named, States of solicitation, revenues, the amount sold or left, the number of investors (unless more than 35 are now not accredited), a minimum investment that went up or fell by at most 10 percent, and commissions or payments to insiders that fell or rose by at most 10 percent. */
  other_change?: YesNo;
  /** Has a court ever enjoined the company, a predecessor or an affiliate for failing to file Form D? */
  enjoined?: YesNo;
  /** Has the SEC decided, for good cause, that the exemption need not be denied? */
  sec_relief?: YesNo;
  /** Which exemption has the company chosen: Rule 506(b) (no public offer) or Rule 506(c) (public offer allowed, accredited investors only)? */
  route?: "Rule 506(b), the quiet round" | "Rule 506(c), the public round";
  /** Has anybody offered the round to the public for the company: a post on X or LinkedIn, an open web page, an advertisement, the press, a podcast, a newsletter, an open event? (messages only to investors whom the company already knew well enough to judge are not public, and neither is filing Form D) */
  public_offer?: YesNo;
  /** Was the offer made only at a demo day with several companies, run by a college or university, a State or local government, a nonprofit, an angel group, an incubator or an accelerator? (an angel group is accredited investors who meet regularly and have set ways to decide, without ties to brokers or advisers; an event of a fund, a law firm or the company itself does not count) */
  demo_day?: YesNo;
  /** Did the event keep the limits: no advertising that names the offering; no advice, negotiation, finder pay or fees beyond reasonable costs for the host; only the fact, amount, type, purpose and unsold part of the offering mentioned; and online guests limited to people of the host, accredited investors, and people invited for their experience in investing or the industry? */
  demo_day_rules?: YesNo;
  /** How many investors who are not accredited have bought from the company under Rule 506(b) in the last 90 days, this round included? (a husband and wife count once, and so do relatives in the same home; a company or trust in which they hold more than half does not count again; an entity formed to invest here counts by its owners) (Total within any 90 days in a row, which can touch 4 calendar months.) */
  unaccredited_90?: Amount;
  /** How many investors in this round are not accredited? (the law accredited settles it for each; directors and executive officers of the company are accredited whatever they earn) */
  unaccredited?: Amount;
  /** Can every investor who is not accredited judge the merits and the risks, alone or with an adviser named in writing who discloses all ties and is no officer, director, employee, affiliate or 10 percent holder of the company? */
  can_judge?: YesNo;
  /** Did each investor who is not accredited get the disclosure that Rule 502(b) asks for before buying (a document like a Regulation A offering circular, with financial statements)? */
  papers_given?: YesNo;
  /** Did the company take reasonable steps to verify that every investor is accredited, and not only have them tick a box? Enough are tax forms of the last two years; bank statements and a credit report of the last three months; a letter of the last three months from a broker-dealer, an SEC-registered adviser, a lawyer or a CPA; or an earlier check within five years with a new written confirmation. */
  verified?: YesNo;
  /** Did the company ask the investors whether they buy for themselves, tell them in writing that resale is restricted, and put a legend on the securities? */
  resale_care?: YesNo;
  /** Is anybody who counts disqualified for a past securities conviction or order? Count the company, predecessors and affiliated issuers, directors, executive officers and other officers who take part, general partners and managing members, holders of 20 percent of the votes, promoters, paid finders, and a fund's manager. (work it out with the law bad_actor) */
  bad_actor_present?: YesNo;
}

export interface PrivateRoundAnswers {
  /** the fifteenth day after the first sale */
  fifteenth_day: string;
  /** the number of days from Monday January 5, 1970 to the fifteenth day */
  days_since_monday: number;
  /** the number of whole weeks in those days */
  whole_weeks: number;
  /** the place of the fifteenth day in its week with Monday as 0 */
  weekday: number;
  /** the first weekday on or after the fifteenth day */
  filing_day: string;
  /** the last day for Form D */
  form_due: string;
  /** the company must file Form D */
  file_form_d: Verdict;
  /** the last day for the yearly amendment */
  next_year_due: string;
  /** the company must renew Form D within a year of the last filing */
  renew_form_d: Verdict;
  /** something in Form D must be corrected or reported */
  change_counts: boolean;
  /** the company must amend Form D as soon as practicable */
  amend_form_d: Verdict;
  /** the filing rule closes Rules 504 and 506 to the company */
  barred_for_filing: boolean;
  /** this is general solicitation */
  solicits: boolean;
  /** the buyers fit the quiet road */
  buyers_fit_b: boolean;
  /** the exemption for quiet rounds is open */
  b_open: boolean;
  /** the exemption for public rounds is open */
  c_open: boolean;
  /** the round is exempt from registration under Rule 506 */
  exempt_round: boolean;
  /** no State may ask for the registration of this round */
  states_kept_out: boolean;
  /** the company must not offer the round to the public */
  stay_quiet: Verdict;
  /** the buyers without accreditation that can still be added now */
  plain_buyers_left: number;
  /** the company must stay at 35 buyers without accreditation in any 90 days */
  keep_to_35: Verdict;
  /** the company must give buyers without accreditation the required information first */
  inform: Verdict;
  /** the company must sell to accredited investors only */
  only_accredited: Verdict;
  /** the company must verify that its investors are accredited */
  verify: Verdict;
  /** a slip like this may be forgiven for buyers it did not concern */
  small_slip: boolean;
}

/** Stock and options for the team under Rule 701 (United States). Leave out what is not known; never guess. */
export interface TeamEquityFacts {
  /** Does the company have to file reports with the SEC under the Exchange Act (is it public)? */
  public_reporting?: YesNo;
  /** If the company reports to the SEC: were these grants offered before it began to? */
  offered_before?: YesNo;
  /** Is the company registered as an investment company, or does it have to register as one? (a fund that uses section 3(c)(1) or 3(c)(7) does not) */
  company_is_fund?: YesNo;
  /** Are the grants made under a written equity plan or a written contract about pay? */
  written_plan?: YesNo;
  /** Who gets the grant? Employees, officers, directors and general partners of a parent, of a majority-owned subsidiary, or of another such subsidiary of the parent count like those of the company; so do insurance agents who work only for it, family who get the grant from such a person by gift or divorce, and former staff if the offer was made while they still worked there. */
  receiver?: "an employee, an officer or a director" | "a consultant or an adviser who is a person" | "a company that gives advice or services" | "an investor or somebody else";
  /** Are the consultant's services about raising money or promoting the company's stock? */
  raises_capital?: YesNo;
  /** Did the person get a copy of the plan or the contract? */
  plan_copy?: YesNo;
  /** Add up all grants of any 12 months in a row, taking the 12 months with the highest sum: options at exercise price times number of shares, on the day of the grant, vested or not; stock at the price paid, and stock and RSUs given for work at the value of the shares. Leave out grants made under another exemption, such as Rule 506. What is the total? (Total within any 365 days in a row, which can touch 2 calendar years.) */
  price_12?: Money;
  /** How many shares of the class do those grants of 12 months cover, vested or not? (Total within any 365 days in a row, which can touch 2 calendar years.) */
  shares_12?: Amount;
  /** What are the total assets in the company's latest balance sheet (not older than the end of its last fiscal year)? */
  balance_assets?: Money;
  /** How many shares of the class are outstanding on the date of that balance sheet (with convertible preferred and exercisable warrants counted as converted, but not options granted under Rule 701)? */
  class_outstanding?: Amount;
  /** Did everybody get the plan summary, the risk factors and financial statements not older than 180 days, a reasonable time before the sale (for options: before the exercise)? */
  full_disclosure?: YesNo;
}

export interface TeamEquityAnswers {
  /** the company may use Rule 701 */
  company_can: boolean;
  /** the person may get securities under Rule 701 */
  person_can: boolean;
  /** fifteen percent of the assets */
  asset_limit: number;
  /** the limit in dollars */
  price_limit: number;
  /** the limit in shares */
  share_limit: number;
  /** the grants are within the greatest of the three limits of Rule 701 */
  within_limits: boolean;
  /** the number of shares that can still be granted under the limit in shares whatever they are worth */
  room_shares: number;
  /** the worth of the grants that can still be made under the limits in dollars */
  room_money: number;
  /** the worth of the grants that can still be made before the full disclosure is due */
  room_plain: number;
  /** the company must give the full disclosure, financial statements included */
  disclose_fully: Verdict;
  /** the grants are exempt under Rule 701 */
  exempt_701: boolean;
}

/** The section 83(b) election (United States). Leave out what is not known; never guess. */
export interface Election83bFacts {
  /** What did the person get: actual shares (also by exercising an option early), an option not yet exercised, or an RSU? */
  got?: "shares of stock" | "an option that is not exercised yet" | "a promise of shares later, such as an RSU";
  /** On the day the person got the shares: could they still lose them, or have to sell them back at cost, by leaving (are they unvested)? A right of first refusal, or a right of the company to buy at full value, is no such risk. */
  at_risk?: YesNo;
  /** Did the person get the shares in connection with their work, founders included? */
  for_work?: YesNo;
  /** On which date did the person get the shares (the day of the purchase or of the early exercise, not the day on which papers were scanned)? */
  transferred_on?: DateText;
  /** Is the last day (the 30th day, or the Monday after it if that is a weekend) a legal holiday in the District of Columbia, or in the whole State of the IRS office to which the election goes? */
  last_day_holiday?: YesNo;
  /** Has the person sent the election to the IRS? */
  election_sent?: YesNo;
  /** On which date was it filed (sent by certified mail, or submitted online)? It may also be a day before the shares were received. */
  election_on?: DateText;
  /** What is the date today? */
  election_today?: DateText;
  /** What did the person pay for the shares, all together? */
  paid?: Money;
  /** What were the shares worth on the day the person got them, all together (as if there were no vesting)? */
  value_then?: Money;
  /** On which date did (or will) these shares vest? */
  vested_on?: DateText;
  /** What were (or could) these shares be worth on the day they vest, all together? */
  value_vested?: Money;
}

export interface Election83bAnswers {
  /** the thirtieth day */
  thirtieth_day: string;
  /** the number of days from Monday January 5, 1970 to the thirtieth day */
  e_days: number;
  /** the number of whole weeks in those days */
  e_weeks: number;
  /** the place of the thirtieth day in its week with Monday as 0 */
  e_weekday: number;
  /** the first weekday on or after the thirtieth day */
  e_weekday_due: string;
  /** the last day for the election */
  election_due: string;
  /** the person can make the election */
  can_elect: boolean;
  /** a valid election was made */
  elected: boolean;
  /** there is still time for the election */
  still_time: boolean;
  /** the income in the year the person got the shares */
  income_now: number;
  /** the income on the day the shares vest */
  income_later: number;
  /** the day after which the time of holding runs */
  holding_from: string;
  /** the loss that counts if the person leaves and gets nothing back */
  loss_if_left: number;
}

/** When a startup fails: ordinary losses under section 1244 (United States). Leave out what is not known; never guess. */
export interface StartupLossFacts {
  /** How much did the person lose on the stock (what it cost less what they got; the whole cost if it is worthless)? Leave out money added later for which no shares were issued. If they gave property that was worth less than its cost for tax, take the value it had on that day in place of the cost. */
  loss?: Money;
  /** How much other loss on section 1244 stock does the person report in the same year? ($0 if none) */
  other_1244?: Money;
  /** Does the person file a joint return for the year? */
  joint?: YesNo;
  /** Was the stock issued by the company directly to this person (or to a partnership of which they were a partner at that time)? Answer no for a trust, an estate or a corporation, and for stock got by gift, by inheritance or from another holder. */
  person_holder?: YesNo;
  /** What did the person give the company for the stock? (an invention, code or equipment is other property) */
  issued_for?: "money or other property" | "work" | "other stock or securities, such as a note or a SAFE treated as a security";
  /** Is the company a corporation formed in the United States? */
  domestic?: YesNo;
  /** How much money and property had the company received for all its stock and as capital, from everybody, up to and including the issue of this stock? (loans do not count; property counts at what it cost for tax, less the debts that came with it) */
  raised?: Money;
  /** If the company passed $1,000,000 in the tax year of this issue: did it name these very shares as section 1244 stock in its records by the 15th day of the third month after that year (for no more than $1,000,000 less what it had received in earlier years)? */
  named?: YesNo;
  /** If the company passed $1,000,000 in the tax year of this issue and named no shares: take $1,000,000 less what it had received for stock and as capital in earlier tax years, and divide it by all that it received for stock and as capital in that tax year. What is the result in hundredths of a percent? (5000 for one half, 3333 for one third; 0 if it had already passed $1,000,000 in an earlier tax year) */
  counting_rate?: Amount;
  /** In its last 5 tax years before the loss (or since it began, if it is younger), did more than half of the company's gross receipts come from its business, and not from royalties, rents, dividends, interest, annuities or sales of securities (of which only the gain counts)? */
  receipts_active?: YesNo;
  /** Over those years, were the company's deductions higher than its gross income? (leave out losses carried from other years and the special deduction for dividends received) */
  lost_money?: YesNo;
}

export interface StartupLossAnswers {
  /** the company was small enough when it issued the stock */
  small_corporation: boolean;
  /** the condition on receipts is met */
  receipts_ok: boolean;
  /** the stock is section 1244 stock */
  is_1244: boolean;
  /** the loss that counts under section 1244 before the yearly limit */
  counting_loss: number;
  /** the most ordinary loss for the year */
  yearly_limit: number;
  /** the limit that other losses leave */
  limit_after_others: number;
  /** the part that is an ordinary loss */
  ordinary_loss: number;
  /** the part that stays a capital loss */
  capital_loss: number;
}

/** Worker Adjustment and Retraining Notification Act (United States). Leave out what is not known; never guess. */
export interface WarnFacts {
  /** How many people does the company employ, at all its sites together, on the day on which the notice is due, not counting part-timers? (Leave out anybody who averages under 20 hours a week or was employed for fewer than 6 of the last 12 months, even full-time. Count people on leave, and those on a temporary layoff who expect to be called back.) */
  workforce?: Amount;
  /** Counting part-timers, are there at least 100 people who together work at least 4,000 hours a week, without overtime? */
  aggregate_hours?: YesNo;
  /** How many people work at the site on the day on which the notice is due, not counting part-timers? (A site is one place or neighboring buildings; places apart are one site only if they share staff, equipment and purpose. Leave out anybody who averages under 20 hours a week or was employed for fewer than 6 of the last 12 months, even full-time. Remote and travelling staff count at the site to which they report.) */
  site_staff?: Amount;
  /** How many people at the site (no part-timers) lose their jobs within any 30 days? (Leave out anybody who averages under 20 hours a week or was employed for fewer than 6 of the last 12 months, even full-time. Count dismissals, layoffs of more than 6 months, and hours cut by more than half in each of 6 months; not people who quit, retired or were dismissed for cause, staff of another firm, or, when work is moved or merged, people who were offered a transfer within commuting distance or accepted one farther away, with a break of at most 6 months.) (Total within any 30 days in a row, which can touch 3 calendar months.) */
  losses_30?: Amount;
  /** How many people at the site (no part-timers) lose their jobs within any 90 days, all rounds together? (Leave out anybody who averages under 20 hours a week or was employed for fewer than 6 of the last 12 months, even full-time. Count dismissals, layoffs of more than 6 months, and hours cut by more than half in each of 6 months; not people who quit, retired or were dismissed for cause, staff of another firm, or, when work is moved or merged, people who were offered a transfer within commuting distance or accepted one farther away, with a break of at most 6 months.) (Total within any 90 days in a row, which can touch 4 calendar months.) */
  losses_90?: Amount;
  /** Do these job losses come from shutting down the site, or a separate building or unit within it (a product, an operation or a function of its own), for good or for a time? (It is a shutdown even if a few people stay on; cuts spread over units that go on are not.) */
  shutdown?: YesNo;
  /** Can the employer show that the rounds of job losses have separate and distinct causes, and were not split up to get around the law? */
  separate_causes?: YesNo;
  /** Is a natural disaster, such as a flood, an earthquake, a drought or a storm, the direct cause? (A pandemic is not one, and an indirect effect, such as lost customers after a storm elsewhere, does not count.) */
  natural_disaster?: YesNo;
  /** Was it caused by business circumstances that could not reasonably be foreseen 60 days before: something sudden and outside the employer's control, such as the loss of a main contract, a strike at a main supplier, a sudden slump or a closing ordered by the government? (Not a decline that could be seen coming.) */
  unforeseeable?: YesNo;
  /** How many calendar days of written notice were given before the job ended, to the employee or to the union that represents them (for an employer: the shortest notice that anybody got)? (Pay in place of notice is not notice.) In days. */
  notice_days?: Amount;
  /** Was as much notice given as was practicable, with a short statement of the reason for giving less? */
  notice_practicable?: YesNo;
  /** For how many calendar days had this employee been employed, from the first day to the last? In days. */
  days_employed?: Amount;
  /** In which State is the site? (The federal courts there decide whether back pay counts working days or calendar days.) */
  site_state?: "Delaware, New Jersey or Pennsylvania" | "Louisiana, Mississippi or Texas" | "Kentucky, Michigan, Ohio or Tennessee" | "Arkansas, Iowa, Minnesota, Missouri, Nebraska, North Dakota or South Dakota" | "Alaska, Arizona, California, Hawaii, Idaho, Montana, Nevada, Oregon or Washington" | "Colorado, Kansas, New Mexico, Oklahoma, Utah or Wyoming" | "another State";
  /** On what day did this employee work last? */
  own_last_day?: DateText;
  /** On how many days of the stretch of missing notice would this employee have worked? The stretch begins on the day AFTER the last day of work and has as many days as notice is missing: at most 60, and at most half of the days of employment (pay_from and pay_until give it). In a table, for no notice at all: workdays(last_day + 1, last_day + 60). At five days a week that is 42 after a Friday and up to 44 after another day. In days. */
  workdays?: Amount;
  /** What was this employee's regular pay for one day (the higher of the last rate and the average over the last three years)? */
  daily_pay?: Money;
  /** On what day does the written notice reach the employees, or the union that represents them? (For a plan: the day on which you want to give it.) */
  notice_given_on?: DateText;
  /** On what day is the last day of employment of the first person of this round? (Each later round needs its own full notice: ask again with its first day.) */
  first_loss_on?: DateText;
  /** Did the employer pay everybody the full back pay and benefits within three weeks of ordering the layoff? */
  paid_in_time?: YesNo;
}

export interface WarnAnswers {
  /** a natural disaster still leaves a duty to give as much notice as is practicable */
  disaster_notice: boolean | number;
  /** the employer is covered */
  covered: boolean;
  /** there is a plant closing */
  closing: boolean;
  /** there is a mass layoff */
  mass_layoff: boolean;
  /** the notice that must be given */
  notice_required: number;
  /** the employer must give 60 days of written notice */
  give_notice: Verdict;
  /** the days of notice that are missing */
  violation_days: number;
  /** where no court of appeals has decided it, back pay counts every calendar day */
  undecided_days: boolean | number;
  /** back pay counts every calendar day of missing notice */
  calendar_days: boolean;
  /** the first day of the stretch for which back pay is due */
  pay_from: string;
  /** the last day of the stretch for which back pay is due */
  pay_until: string;
  /** the back pay owed to this employee */
  back_pay: number;
  /** the job losses that are added up */
  losses_counted: number;
  /** the number of job losses from which notice is due */
  losses_trigger: number;
  /** the job losses that are still possible before notice is due */
  losses_left: number;
  /** the first day on which a job may end if notice is due */
  first_end_day: string;
  /** the last day for the notice if notice is due */
  last_notice_day: string;
  /** the most that the local government can claim for missing notice */
  civil_penalty: number;
}

/** California WARN Act (California, United States). Leave out what is not known; never guess. */
export interface CalWarnFacts {
  /** How many people does the company employ, at all its sites together, on the day on which the notice is due, not counting part-timers? (Leave out anybody who averages under 20 hours a week or was employed for fewer than 6 of the last 12 months, even full-time. Count people on leave, and those on a temporary layoff who expect to be called back.) */
  workforce?: Amount;
  /** Counting part-timers, are there at least 100 people who together work at least 4,000 hours a week, without overtime? */
  aggregate_hours?: YesNo;
  /** How many people work at the site on the day on which the notice is due, not counting part-timers? (A site is one place or neighboring buildings; places apart are one site only if they share staff, equipment and purpose. Leave out anybody who averages under 20 hours a week or was employed for fewer than 6 of the last 12 months, even full-time. Remote and travelling staff count at the site to which they report.) */
  site_staff?: Amount;
  /** How many people at the site (no part-timers) lose their jobs within any 30 days? (Leave out anybody who averages under 20 hours a week or was employed for fewer than 6 of the last 12 months, even full-time. Count dismissals, layoffs of more than 6 months, and hours cut by more than half in each of 6 months; not people who quit, retired or were dismissed for cause, staff of another firm, or, when work is moved or merged, people who were offered a transfer within commuting distance or accepted one farther away, with a break of at most 6 months.) (Total within any 30 days in a row, which can touch 3 calendar months.) */
  losses_30?: Amount;
  /** How many people at the site (no part-timers) lose their jobs within any 90 days, all rounds together? (Leave out anybody who averages under 20 hours a week or was employed for fewer than 6 of the last 12 months, even full-time. Count dismissals, layoffs of more than 6 months, and hours cut by more than half in each of 6 months; not people who quit, retired or were dismissed for cause, staff of another firm, or, when work is moved or merged, people who were offered a transfer within commuting distance or accepted one farther away, with a break of at most 6 months.) (Total within any 90 days in a row, which can touch 4 calendar months.) */
  losses_90?: Amount;
  /** Do these job losses come from shutting down the site, or a separate building or unit within it (a product, an operation or a function of its own), for good or for a time? (It is a shutdown even if a few people stay on; cuts spread over units that go on are not.) */
  shutdown?: YesNo;
  /** Can the employer show that the rounds of job losses have separate and distinct causes, and were not split up to get around the law? */
  separate_causes?: YesNo;
  /** Is a natural disaster, such as a flood, an earthquake, a drought or a storm, the direct cause? (A pandemic is not one, and an indirect effect, such as lost customers after a storm elsewhere, does not count.) */
  natural_disaster?: YesNo;
  /** Was it caused by business circumstances that could not reasonably be foreseen 60 days before: something sudden and outside the employer's control, such as the loss of a main contract, a strike at a main supplier, a sudden slump or a closing ordered by the government? (Not a decline that could be seen coming.) */
  unforeseeable?: YesNo;
  /** How many calendar days of written notice were given before the job ended, to the employee or to the union that represents them (for an employer: the shortest notice that anybody got)? (Pay in place of notice is not notice.) In days. */
  notice_days?: Amount;
  /** Was as much notice given as was practicable, with a short statement of the reason for giving less? */
  notice_practicable?: YesNo;
  /** For how many calendar days had this employee been employed, from the first day to the last? In days. */
  days_employed?: Amount;
  /** In which State is the site? (The federal courts there decide whether back pay counts working days or calendar days.) */
  site_state?: "Delaware, New Jersey or Pennsylvania" | "Louisiana, Mississippi or Texas" | "Kentucky, Michigan, Ohio or Tennessee" | "Arkansas, Iowa, Minnesota, Missouri, Nebraska, North Dakota or South Dakota" | "Alaska, Arizona, California, Hawaii, Idaho, Montana, Nevada, Oregon or Washington" | "Colorado, Kansas, New Mexico, Oklahoma, Utah or Wyoming" | "another State";
  /** On what day did this employee work last? */
  own_last_day?: DateText;
  /** On how many days of the stretch of missing notice would this employee have worked? The stretch begins on the day AFTER the last day of work and has as many days as notice is missing: at most 60, and at most half of the days of employment (pay_from and pay_until give it). In a table, for no notice at all: workdays(last_day + 1, last_day + 60). At five days a week that is 42 after a Friday and up to 44 after another day. In days. */
  workdays?: Amount;
  /** What was this employee's regular pay for one day (the higher of the last rate and the average over the last three years)? */
  daily_pay?: Money;
  /** On what day does the written notice reach the employees, or the union that represents them? (For a plan: the day on which you want to give it.) */
  notice_given_on?: DateText;
  /** On what day is the last day of employment of the first person of this round? (Each later round needs its own full notice: ask again with its first day.) */
  first_loss_on?: DateText;
  /** Did the employer pay everybody the full back pay and benefits within three weeks of ordering the layoff? */
  paid_in_time?: YesNo;
  /** What is the most people the site in California has employed at any time in the last 12 months? Count everybody: part-timers, and people hired a short time ago. */
  site_persons?: Amount;
  /** How many people at the site are laid off for lack of work or money within any 30 days? Count part-timers, and furloughs however short; leave out who quits, retires or is dismissed for cause, and who worked there in fewer than 6 of the 12 months before the notice was due (60 days before the layoff). (Total within any 30 days in a row, which can touch 3 calendar months.) */
  ca_laid_off?: Amount;
  /** Is all or nearly all of the site moving 100 miles or more away? */
  moves_away?: YesNo;
  /** Is the site stopping all or nearly all of its operations? */
  ceases?: YesNo;
  /** Is it made necessary by a physical calamity (fire, earthquake) or an act of war? Lost customers or a bad market: no. */
  calamity?: YesNo;
  /** Did the Employment Development Department determine that the employer was actively seeking capital or business that would have avoided this, and that giving notice would have cost it that money? */
  capital_sought?: YesNo;
  /** On what day is (or was) the written notice to be given? */
  ordered_on?: DateText;
  /** On what day does the layoff, move or closing take effect: the first day on which somebody is without work for it (for several rounds within 30 days, the day of the first round)? */
  ca_layoff_day?: DateText;
  /** Is it caused, wholly or in substantial part, by an AI system or other automation replacing jobs? */
  automation?: YesNo;
  /** Does the notice start with the words of section 1401(d), that it is for a technology displacement, and give the number, jobs and places of the automated positions, the functions automated and the kind of system? */
  automation_stated?: YesNo;
  /** What is this employee's pay for one day, at the final rate or at the average of the last three years, whichever is higher? */
  ca_daily_pay?: Money;
  /** Did this employee work for the employer in at least 6 of the 12 months before the notice was due (60 days before the layoff, not the day of the layoff)? */
  half_year?: YesNo;
  /** Did the employer pay every affected employee the full back pay and benefits within three weeks of ordering the layoff? */
  paid_in_three_weeks?: YesNo;
}

export interface CalWarnAnswers {
  /** a natural disaster still leaves a duty to give as much notice as is practicable */
  disaster_notice: boolean | number;
  /** the employer is covered */
  covered: boolean;
  /** there is a plant closing */
  closing: boolean;
  /** there is a mass layoff */
  mass_layoff: boolean;
  /** the notice that must be given */
  notice_required: number;
  /** the employer must give 60 days of written notice */
  give_notice: Verdict;
  /** the days of notice that are missing */
  violation_days: number;
  /** where no court of appeals has decided it, back pay counts every calendar day */
  undecided_days: boolean | number;
  /** back pay counts every calendar day of missing notice */
  calendar_days: boolean;
  /** the first day of the stretch for which back pay is due */
  pay_from: string;
  /** the last day of the stretch for which back pay is due */
  pay_until: string;
  /** the back pay owed to this employee */
  back_pay: number;
  /** the job losses that are added up */
  losses_counted: number;
  /** the number of job losses from which notice is due */
  losses_trigger: number;
  /** the job losses that are still possible before notice is due */
  losses_left: number;
  /** the first day on which a job may end if notice is due */
  first_end_day: string;
  /** the last day for the notice if notice is due */
  last_notice_day: string;
  /** the most that the local government can claim for missing notice */
  civil_penalty: number;
  /** the establishment is covered by California's act */
  ca_covered: boolean;
  /** there is a mass layoff, a relocation or a termination under California's act */
  ca_event: boolean;
  /** the notice that California requires */
  ca_notice: number;
  /** the last day to give the notice that California requires */
  ca_notice_by: string;
  /** the employer must give 60 days of written notice under California law */
  ca_give_notice: Verdict;
  /** the notice must say which jobs artificial intelligence or automation replaces */
  say_automation: Verdict;
  /** the days of notice missing under California law */
  ca_missing: number;
  /** the back pay that California law gives this employee */
  ca_back_pay: number;
  /** the most that the state can fine the employer */
  ca_civil_penalty: number;
}

/** Companion chatbots in California (California, United States). Leave out what is not known; never guess. */
export interface CaChatbotsFacts {
  /** For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)? */
  on_day?: DateText;
  /** How many people does the company employ in all, everywhere, part-timers included? */
  employees?: Amount;
  /** What was the company's gross revenue in the last full calendar year, worldwide and without affiliates? */
  revenue?: Money;
  /** What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year? */
  group_revenue?: Money;
  /** Can people in California use the chatbot? */
  in_ca?: YesNo;
  /** Can people in New York State use the chatbot? */
  in_ny?: YesNo;
  /** Can people in Colorado use the chatbot? */
  in_co?: YesNo;
  /** Is the chatbot only for customer service, efficiency, research or technical help, and unable to answer about anything else? */
  narrow?: YesNo;
  /** Is the chatbot designed, marketed and used only for customer service, shopping, work, research or technical help (a general assistant is not)? */
  business_tool?: YesNo;
  /** Does only the company's own staff use the chatbot, for work? */
  internal_only?: YesNo;
  /** Can the chatbot, with human-like answers, meet somebody's social needs and keep up a relationship over several conversations? */
  social?: YesNo;
  /** Does the chatbot use personal things that the user told it more than 12 hours ago or in an earlier conversation? */
  remembers?: YesNo;
  /** Does the chatbot ask emotional questions that nobody prompted? */
  asks_feelings?: YesNo;
  /** What did your age check find for this user: an adult, a child, or was there no check that the law accepts? */
  age?: "adult" | "child" | "not determined";
  /** Does the chatbot notice talk of suicide or self-harm and refer the person to a crisis line, by a written protocol? */
  protocol?: YesNo;
  /** What is the longest time that a user goes on talking without being told that it is not human, from the start or from one notice to the next, or to the end of the conversation? (A chatbot that never says it again in a long conversation: 1000, not 0. For one conversation that took place: its longest stretch without a notice.) In hours. */
  reminder?: Amount;
  /** Does the chatbot say that it is not human at the start of each user's first conversation of the day? (Once a day is enough: for one later conversation of the same user on the same day, answer yes.) */
  says_at_start?: YesNo;
  /** Could a reasonable person using the chatbot believe that it is a human? */
  seems_human?: YesNo;
  /** Did the company send this year's report to California's Office of Suicide Prevention: how often it referred users to a crisis line, and its protocols on suicidal thoughts? */
  yearly_report?: YesNo;
  /** Does the company keep everybody under 18 out, with an age check that California law accepts (the age determined under Civil Code sections 1798.500 and following)? */
  adults_only?: YesNo;
  /** How long may a child use the chatbot in one go, by default, in hours (24 if there is no limit)? In hours. */
  session?: Amount;
  /** How long may a child use the company's companion chatbots, all together, in one day, by default, in hours (24 if there is no limit)? In hours. */
  per_day?: Amount;
  /** By default, does the chatbot use earlier conversations with a child in later ones? Memory needed only for safety, to know the user or for settings does not count, nor do saved conversations that a child of 16 or older can reopen and that build no profile. */
  memory_on?: YesNo;
  /** Is the user 16 or older, and do effective controls keep earlier conversations from weakening the safety measures for children? */
  guardrails?: YesNo;
  /** Before the chatbot or a big change to it came out, did the company assess in writing the risks for children (physical, financial and severe emotional harm, privacy, discrimination), say how it did so, and reduce the risks that it found? */
  risk_report?: YesNo;
  /** On what day did the chatbot, or the latest substantial change to it, become available to people in California? */
  bot_released?: DateText;
  /** Did an independent auditor check the safety of children in the last two years? */
  audited?: YesNo;
  /** Is the chatbot built into a physical toy designed, sold or made for play by children under 16? */
  toy?: YesNo;
  /** How many children were affected? */
  children?: Amount;
  /** Was the violation intentional? */
  on_purpose?: YesNo;
  /** How many violations injured this person? */
  breaches?: Amount;
  /** What are the actual damages of this person? */
  real_loss?: Money;
}

export interface CaChatbotsAnswers {
  /** the chatbot is a companion chatbot under California law */
  ca_companion: boolean;
  /** California protects this user as a child */
  as_child: boolean;
  /** the company must say clearly that the chatbot is not human */
  ca_say_machine: Verdict;
  /** in 2026 the company must tell a child that the chatbot is a machine, and remind the child of it at least every three hours */
  ca_remind_child: Verdict;
  /** the company must have a protocol for talk of suicide and self-harm under California law */
  ca_protocol: Verdict;
  /** the company must report every year to the Office of Suicide Prevention */
  ca_yearly: Verdict;
  /** the company must assess and reduce the risks for children before the release */
  ca_assess: Verdict;
  /** the chatbot must stop after one hour in a session and two hours in a day, and forget earlier conversations except under strong controls from the age of 16, unless a parent changes it */
  ca_limits: Verdict;
  /** an independent auditor must check the safety of children */
  ca_audit: Verdict;
  /** nobody may make or sell toys with a companion chatbot */
  no_toys: Verdict;
  /** the highest civil penalty for violations of the rules for children */
  child_fine: number;
  /** the damages for a person injured by a violation */
  injured_gets: number;
}

/** A company with people in San Francisco (California, United States). Leave out what is not known; never guess. */
export interface CompanyFacts {
  /** For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)? */
  on_day?: DateText;
  /** How many people does the company employ in all, everywhere, part-timers included? */
  employees?: Amount;
  /** What was the company's gross revenue in the last full calendar year, worldwide and without affiliates? */
  revenue?: Money;
  /** What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year? */
  group_revenue?: Money;
}

export interface CompanyAnswers {
}

/** After a data breach in California (California, United States). Leave out what is not known; never guess. */
export interface CaDataBreachFacts {
  /** For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)? */
  on_day?: DateText;
  /** How many people does the company employ in all, everywhere, part-timers included? */
  employees?: Amount;
  /** What was the company's gross revenue in the last full calendar year, worldwide and without affiliates? */
  revenue?: Money;
  /** What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year? */
  group_revenue?: Money;
  /** Does the company do business in California for profit (a nonprofit: no), and does it decide why and how personal data are used, alone or with others (rather than only working on data for a customer)? */
  in_business?: YesNo;
  /** Of how many people or households in California does the company buy, sell or share personal data in a year, each counted once for all three together? Selling means for money or anything else of value; sharing means for advertising across sites, even without money. Data that it only collects and uses itself, gives to a service provider under a contract, or passes on because the person asked do not count. */
  traded?: Amount;
  /** What percentage of the company's yearly revenue comes from selling personal data, or sharing them for advertising (in whole percent, rounded down: 49.9 is 49)? */
  trade_percent?: Amount;
  /** On what day did the company get the request (to delete, to correct, to know)? The day of receipt itself is not counted, and the time runs from then, even if checking who asks takes longer. */
  asked_on?: DateText;
  /** What does the person ask for? To delete or correct data, or to know or get a copy of what the company has: to delete, correct or know (45 calendar days). To opt out of the sale or sharing of data, or to limit the use of sensitive data: to stop a use of the data (15 business days, and no confirmation). */
  request_kind?: "to delete, correct or know" | "to stop a use of the data";
  /** Did the company tell the person within 45 calendar days of the request that it needs more time, and why? A notice after the 45 days, or one without a reason: no. Being late without a word: no. */
  told_longer?: YesNo;
  /** On what day did the company answer: do what was asked, or refuse and say why (or today's date, if it still has not)? A mere confirmation of receipt is no answer. */
  answered_on?: DateText;
  /** After how many business days did the company confirm that it got the request (not calendar days; the first business day after the request is 1)? */
  confirm_days?: Amount;
  /** Only for a request to stop the sale, the sharing or the use of sensitive data: after how many business days did the company stop (the first business day after the day of the request is 1; if it still has not, count to today)? In a table: workdays(request + 1, stop), with the columns of the two days. */
  stop_days?: Amount;
  /** How many violations were there (often one for each person affected)? */
  privacy_violations?: Amount;
  /** Were the violations intentional, or did they concern the data of children who the company knew were under 16? */
  aggravated?: YesNo;
  /** Of how many residents of California were personal data taken in this one breach (staff count too; leave out people in other States)? An employee who saw data in good faith for the work is no breach: 0. */
  taken?: Amount;
  /** Does the company or organization (a nonprofit counts too) do business in California, and does it own or license the data? Yes also if the breach was at a vendor that kept the data for it; no for that vendor, which only keeps data of others. */
  holds_data?: YesNo;
  /** Were the data readable for whoever took them (not encrypted, or taken together with the key)? */
  readable?: YesNo;
  /** Were names taken together with a Social Security, driver's license, state ID, tax, passport, military or other government ID number; with a card or account number and the code that opens it; or with medical, health insurance, biometric, genetic or license plate reader data; or were user names or email addresses taken with the password or security answer? Names with only addresses, phone numbers, birth dates, photos or purchases, or data from public government records: no. */
  serious_data?: YesNo;
  /** Did the breach happen because the company did not keep security that was reasonable for such data? */
  careless?: YesNo;
  /** On what day did this company itself discover the breach, or get told of it, whichever came first? If a vendor was breached: the day on which the vendor told this company, not the day on which the vendor found out. */
  found_on?: DateText;
  /** On what day were the people told, the last of them if the letters went out on several days (or today's date, if they still are not)? */
  told_on?: DateText;
  /** On what day did the Attorney General get a copy of the notice (or today's date)? */
  state_told_on?: DateText;
  /** Did the police say that a notice would get in the way of their investigation (a report to them is not enough), or does the company still need time to find out how large the breach is or to repair the system? */
  police?: YesNo;
  /** Does this company only keep the data for a customer or somebody else who owns them (a vendor, a host, a payroll service)? */
  keeps_for_others?: YesNo;
  /** What are the actual damages of each person, on average ($0 if nobody can show a loss)? */
  each_loss?: Money;
}

export interface CaDataBreachAnswers {
  /** the revenue above which the privacy act applies */
  ccpa_line: number;
  /** the privacy act applies to the company */
  ccpa_business: boolean;
  /** the last day for the answer */
  answer_by: string;
  /** the last day to tell the person that the company needs more time */
  extend_by: string;
  /** the days by which the answer came too late */
  answer_late: number;
  /** the company must confirm the request within 10 business days */
  confirm_request: Verdict;
  /** the company must answer the request in time */
  answer_request: Verdict;
  /** the company must stop the use of the data within 15 business days */
  stop_use: Verdict;
  /** the highest fine for these violations */
  privacy_fine: number;
  /** the people must be told of the breach */
  notice_due: boolean;
  /** a copy of the notice goes to the Attorney General */
  copy_due: boolean;
  /** the company must tell the owner of the data at once */
  tell_owner: boolean;
  /** the last day to tell the people */
  tell_by: string;
  /** the days by which the people were told too late */
  told_late: number;
  /** the last day to send the Attorney General a copy */
  state_tell_by: string;
  /** the company must tell the people within 30 days */
  tell_people: Verdict;
  /** the company must send the Attorney General a copy within 15 days of telling the people */
  tell_state: Verdict;
  /** the people can claim fixed damages */
  may_sue: boolean;
  /** the lowest damages if everybody sues */
  least_damages: number;
  /** the highest damages if everybody sues */
  most_damages: number;
}

/** Data brokers in California (Delete Act) (California, United States). Leave out what is not known; never guess. */
export interface CaDataBrokersFacts {
  /** For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)? */
  on_day?: DateText;
  /** How many people does the company employ in all, everywhere, part-timers included? */
  employees?: Amount;
  /** What was the company's gross revenue in the last full calendar year, worldwide and without affiliates? */
  revenue?: Money;
  /** What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year? */
  group_revenue?: Money;
  /** Does the company do business in California for profit (a nonprofit: no), and does it decide why and how personal data are used, alone or with others (rather than only working on data for a customer)? */
  in_business?: YesNo;
  /** Of how many people or households in California does the company buy, sell or share personal data in a year, each counted once for all three together? Selling means for money or anything else of value; sharing means for advertising across sites, even without money. Data that it only collects and uses itself, gives to a service provider under a contract, or passes on because the person asked do not count. */
  traded?: Amount;
  /** What percentage of the company's yearly revenue comes from selling personal data, or sharing them for advertising (in whole percent, rounded down: 49.9 is 49)? */
  trade_percent?: Amount;
  /** On what day did the company get the request (to delete, to correct, to know)? The day of receipt itself is not counted, and the time runs from then, even if checking who asks takes longer. */
  asked_on?: DateText;
  /** What does the person ask for? To delete or correct data, or to know or get a copy of what the company has: to delete, correct or know (45 calendar days). To opt out of the sale or sharing of data, or to limit the use of sensitive data: to stop a use of the data (15 business days, and no confirmation). */
  request_kind?: "to delete, correct or know" | "to stop a use of the data";
  /** Did the company tell the person within 45 calendar days of the request that it needs more time, and why? A notice after the 45 days, or one without a reason: no. Being late without a word: no. */
  told_longer?: YesNo;
  /** On what day did the company answer: do what was asked, or refuse and say why (or today's date, if it still has not)? A mere confirmation of receipt is no answer. */
  answered_on?: DateText;
  /** After how many business days did the company confirm that it got the request (not calendar days; the first business day after the request is 1)? */
  confirm_days?: Amount;
  /** Only for a request to stop the sale, the sharing or the use of sensitive data: after how many business days did the company stop (the first business day after the day of the request is 1; if it still has not, count to today)? In a table: workdays(request + 1, stop), with the columns of the two days. */
  stop_days?: Amount;
  /** How many violations were there (often one for each person affected)? */
  privacy_violations?: Amount;
  /** Were the violations intentional, or did they concern the data of children who the company knew were under 16? */
  aggravated?: YesNo;
  /** Does the company knowingly collect personal data of people it has no direct relationship with, and sell them to others, for money or anything else of value? Data only of its own customers, or handed only to its own service providers: no. */
  sells_strangers?: YesNo;
  /** Are these data covered by the Fair Credit Reporting Act, the Gramm-Leach-Bliley Act (banks and finance), or California's insurance or health privacy laws? Only the data that such a law covers are free: if the company also sells other data, no. */
  other_regime?: YesNo;
  /** Is the company registered as a data broker with the State (since 2024 with the California Privacy Protection Agency, before with the Attorney General)? */
  registered?: YesNo;
  /** For how many days was the registration missing, counted from February 1 (it is due by January 31 for the year before) until it was made, or until today? */
  unregistered_days?: Amount;
  /** How many calendar days after a request through the State's deletion system reached the company were the data deleted (or: how long has it been waiting)? Do not count a request for which the company held no data about the person, nor one that it need not follow because an exception lets it keep the data. */
  delete_days?: Amount;
  /** On which day did the company receive these requests through the State's deletion system? (Not the day of the violation, nor today. The time to delete was 45 days for requests received until the end of 2026, and is 30 days for later ones: ask about the two groups apart.) */
  received_on?: DateText;
  /** How many requests to delete waited so long (leave out those without any data about the person, and those under an exception)? */
  delete_requests?: Amount;
}

export interface CaDataBrokersAnswers {
  /** the revenue above which the privacy act applies */
  ccpa_line: number;
  /** the privacy act applies to the company */
  ccpa_business: boolean;
  /** the last day for the answer */
  answer_by: string;
  /** the last day to tell the person that the company needs more time */
  extend_by: string;
  /** the days by which the answer came too late */
  answer_late: number;
  /** the company must confirm the request within 10 business days */
  confirm_request: Verdict;
  /** the company must answer the request in time */
  answer_request: Verdict;
  /** the company must stop the use of the data within 15 business days */
  stop_use: Verdict;
  /** the highest fine for these violations */
  privacy_fine: number;
  /** the company is a data broker */
  data_broker: boolean;
  /** the company must register as a data broker */
  register_broker: Verdict;
  /** the number of days that the company has to carry out a request to delete */
  days_allowed: number;
  /** the company must delete in time what a request on the State's list names */
  delete_all: Verdict;
  /** the last day to carry out the requests */
  last_day: string;
  /** the fines for a data broker */
  broker_fine: number;
}

/** Exempt from overtime in California (California, United States). Leave out what is not known; never guess. */
export interface CaExemptFacts {
  /** Which year is it about (2019 to 2027)? */
  ex_year?: "2019" | "2020" | "2021" | "2022" | "2023" | "2024" | "2025" | "2026" | "2027";
  /** If it is about a year before 2023: did the employer have 25 or fewer employees then? (The State's minimum wage was lower for them until the end of 2022.) */
  few_employees?: YesNo;
  /** Does more than half of the working time go, with real independent judgment, to managing the business or a department (directing two or more employees, with a say in hiring and firing); to office work on policy or on running the business or that of its customers; or to a licensed (law, medicine, dentistry, optometry, architecture, engineering, teaching, accounting), learned or artistic profession? A title alone, or routine, sales or production work: no. */
  office_work?: YesNo;
  /** Does more than half of the working time go, with real independent judgment, to systems analysis (also finding out what users need) or to designing, developing, documenting, testing or changing software? Operating or repairing computers, drafting with design software, writing manuals or web content, or making film effects: no. */
  software_work?: YesNo;
  /** Is the person highly skilled in software and able to work without close supervision (not a trainee or entry-level)? */
  highly_skilled?: YesNo;
  /** Is the person paid by the hour rather than a fixed salary? */
  by_the_hour?: YesNo;
  /** What is the salary for one month, before taxes (without bonus and stock)? For part-time work take what is really paid: the line is that of a full-time job and does not go down. */
  month_salary?: Money;
  /** What is the salary for one year (without bonus and stock; for part-time work what is really paid)? */
  year_salary?: Money;
  /** If paid by the hour, how much? */
  hour_pay?: Money;
  /** How many hours does the person work in a usual week? In hours. */
  usual_week?: Amount;
}

export interface CaExemptAnswers {
  /** the State's minimum wage for one hour in that year */
  state_wage: number;
  /** the monthly salary that the general exemption needs */
  office_line: number;
  /** the monthly salary that the software exemption needs */
  soft_month: number;
  /** the yearly salary that the software exemption needs */
  soft_year: number;
  /** the hourly pay that the software exemption needs */
  soft_hour: number;
  /** the general exemption applies */
  office_exempt: boolean;
  /** the software exemption applies */
  soft_exempt: boolean;
  /** the employee is exempt from overtime in California */
  ca_is_exempt: boolean;
  /** the yearly salary that federal law needs */
  federal_line: number;
  /** the salary reaches the federal line */
  federal_line_met: boolean;
  /** the time beyond 40 hours in a usual week */
  extra_week: number;
  /** the overtime pay for a year on top of the salary */
  salary_overtime: number;
  /** the raise of the yearly salary that reaches the line for software work */
  soft_raise: number;
  /** the raise of the monthly salary that reaches the line of the general exemption */
  office_raise: number;
}

/** Expenses that the employer must repay (California, United States). Leave out what is not known; never guess. */
export interface CaExpensesFacts {
  /** How much did you spend yourself, or lose as a direct result of the work (for a phone or internet plan: the whole bill for the months in question, even if the work cost nothing extra)? Leave out what the employer paid directly, and trips in your own car that are paid by the mile: they have a question of their own. */
  spent?: Money;
  /** Did you need it to do the job or to follow the employer's directions (not only: was it handy)? The daily way between home and a fixed workplace does not count; trips during the work do. */
  for_work?: YesNo;
  /** How many miles did you drive for the work in your own car (whole miles: add up the trips first and round the sum; 0 if this is about something else)? The daily way between home and the usual workplace does not count; trips between workplaces, to customers or on errands do. Take together only trips with the same rate: 2024, 2025, January to June 2026, July to December 2026. */
  miles?: Amount;
  /** Do you also use it in private, like your own phone or internet at home? */
  private_too?: YesNo;
  /** What share of the use is for work, in percent? */
  work_percent?: Amount;
  /** On what day did you pay it (for trips in your own car: the day of the trip)? */
  spent_on?: DateText;
  /** On what day did the employer repay it (or today's date)? */
  repaid_on?: DateText;
  /** How much did the employer repay for this expense, or for these miles ($0 if nothing)? */
  repaid?: Money;
}

export interface CaExpensesAnswers {
  /** the amount that the employer must repay */
  owed: number;
  /** the pay for 1,000 miles at the rate of the Internal Revenue Service on that day */
  mileage_rate: number;
  /** the pay for the miles at the rate of the Internal Revenue Service */
  mileage_pay: number;
  /** the amount by which the repayment stays below the rate for the miles */
  mileage_short: number;
  /** a government order frees the employer from repaying */
  order_excuses: boolean;
  /** the yearly interest in percent */
  interest_rate: number;
  /** the interest on the amount, if a court or the Labor Commissioner awards it */
  owed_interest: number;
  /** the employer must repay the expense */
  repay_expense: Verdict;
}

/** Final pay when a job ends (California, United States). Leave out what is not known; never guess. */
export interface FinalPayFacts {
  /** Did the employer end the job (a layoff counts)? (no: the person quit) */
  dismissed?: YesNo;
  /** On what day did the job end? */
  ended?: DateText;
  /** If the person quit, how many days before the last day did they give notice (72 hours are 3 days; 0 if none)? In days. */
  quit_notice?: Amount;
  /** On what day were all final wages paid, unused vacation included, unused sick leave and repaid expenses not (or today's date, if they still are not)? If it came in parts: the day of the last part. If the person quit without notice and asked for payment by mail: the day of mailing. */
  paid_on?: DateText;
  /** Did the employer simply not pay on time, without a reasonable ground, backed by some evidence, why NO wages were due at all? Yes if it never disputed that it owed the money, or was slow, forgot, or was short of money; bad intent is not needed. A dispute about one part does not excuse late payment of the rest: yes. */
  wilful?: YesNo;
  /** Before the wages were paid, did the person sue for them in court, or avoid or refuse payment of the full amount, penalty so far included? (A claim to the Labor Commissioner is not a court action; refusing a part payment does not count.) */
  cut_short?: YesNo;
  /** If the person sued, or refused or avoided the payment: on what day did that first happen? */
  stopped?: DateText;
  /** What are the full wages for one regular working day (for a salary: the year's pay divided by 260)? Take the whole day's pay even if only a small part was unpaid; Eagle counts the days, weekends included. */
  daily_wage?: Money;
}

export interface FinalPayAnswers {
  /** the day the final wages are due */
  due: string;
  /** the days that the final wages were late */
  days_late: number;
  /** the days that the penalty counts, weekends included */
  penalty_days: number;
  /** the day on which the penalty stops growing at the latest */
  penalty_ends: string;
  /** the penalty owed for paying late */
  penalty: number;
  /** the employer must pay all final wages by the due date */
  pay_on_time: Verdict;
}

/** California's law on frontier artificial intelligence (SB 53) (California, United States). Leave out what is not known; never guess. */
export interface CaFrontierFacts {
  /** For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)? */
  on_day?: DateText;
  /** How many people does the company employ in all, everywhere, part-timers included? */
  employees?: Amount;
  /** What was the company's gross revenue in the last full calendar year, worldwide and without affiliates? */
  revenue?: Money;
  /** What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year? */
  group_revenue?: Money;
  /** How much computing power went, or will go, into training your largest model, in units of 10^24 operations, rounded up (10^26 is 100, anything above it at least 101)? Count the first training run, fine-tuning and reinforcement learning, and the training of a model from somebody else that you built on. */
  compute?: Amount;
  /** Is the company about to release a new frontier model, or a substantially changed version of one, to others? */
  deploying?: YesNo;
  /** Did something like this happen: death or injury from stolen weights or from a loss of control; harm from a catastrophic risk come true (such as a cyberattack by the model with more than $1 billion of damage); or a model that, outside of a test, deceived its developer to get around its controls in a way that shows a clearly greater catastrophic risk? */
  incident?: YesNo;
  /** Is there an imminent risk that somebody dies or is seriously injured? */
  imminent?: YesNo;
  /** How many hours after the company learned of the incident did it report it (or: how many hours have passed)? In hours. */
  report_after?: Amount;
  /** How many violations of the same act were there before? */
  earlier_violations?: Amount;
  /** Has the company written and published a frontier AI framework, and does it follow it? It must cover standards, thresholds for catastrophic risk, mitigations, review before release, outside evaluators, updates, security of the weights, safety incidents, internal governance and risks of internal use. */
  ca_framework?: YesNo;
  /** Is a transparency report (or a model card with the same content) published before or together with the release? It must give the company's website, a way to contact it, the release date, languages, kinds of output, intended uses and restrictions; from a company with more than $500 million of yearly revenue, affiliates included, also its risk assessments, their results and the part of outside evaluators. */
  ca_report?: YesNo;
  /** Does the company send the Office of Emergency Services a summary of its assessments of catastrophic risk from internal use, every three months or on another reasonable schedule that it told the Office in writing? */
  ca_summary?: YesNo;
  /** Does the company have employees whose job is to assess, manage or address the risk of critical safety incidents? */
  safety_staff?: YesNo;
  /** Did these employees get a clear notice of their rights to report dangers and violations: a poster at every workplace, with the same for new and remote staff, or once a year in writing with a confirmation from each? */
  ca_rights_notice?: YesNo;
  /** Is there an internal way for them to report anonymously, with a monthly update on what happens? */
  ca_channel?: YesNo;
  /** On which day did the company discover the incident? */
  ca_found_on?: DateText;
}

export interface CaFrontierAnswers {
  /** the company is a developer of a frontier model */
  frontier_developer: boolean;
  /** the company is a large developer of a frontier model */
  large_developer: boolean;
  /** the California act is in force */
  ca_frontier_on: boolean;
  /** the company must publish and follow a framework for the risks of its frontier models under California law */
  ca_publish_framework: Verdict;
  /** the company must publish a transparency report with the release under California law */
  ca_publish_report: Verdict;
  /** the company must send California a summary of the risks of internal use every three months */
  ca_send_summary: Verdict;
  /** the last day for the first report of the incident in California */
  ca_report_by: string;
  /** the time for the first report of the incident in California */
  ca_report_time: number;
  /** the company must report the incident in time under California law */
  ca_report_incident: Verdict;
  /** the company must tell its safety staff about their right to speak up */
  ca_tell_staff: Verdict;
  /** the company must give its safety staff an anonymous way to report dangers */
  ca_open_channel: Verdict;
  /** the highest civil penalty for one violation in California */
  ca_frontier_fine: number;
}

/** Generative AI for the public in California (California, United States). Leave out what is not known; never guess. */
export interface CaGenerativeAiFacts {
  /** For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)? */
  on_day?: DateText;
  /** How many people does the company employ in all, everywhere, part-timers included? */
  employees?: Amount;
  /** What was the company's gross revenue in the last full calendar year, worldwide and without affiliates? */
  revenue?: Money;
  /** What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year? */
  group_revenue?: Money;
  /** Does the company make a generative AI system that the public in California can use, for free or for money, or change one substantially (fine-tuning that changes what it can do counts)? Only using somebody else's system, or making one only for affiliated companies: no. */
  makes_genai?: YesNo;
  /** How many visitors or users does the company's generative AI system have in a month (the largest one, if there are several)? This matters only for days before September 30, 2026. */
  system_users?: Amount;
  /** Can the system make or change pictures, video or sound? Only cropping, resizing, brightness or color, sharpening, converting or removing noise: no. */
  makes_media?: YesNo;
  /** Is the product only a video game without content from users? */
  only_games?: YesNo;
  /** Does everything that the system makes or changes in pictures, video or sound carry a hidden mark, as far as technically feasible, that is very hard to remove and tells (itself or by a link) the maker, the system and version, the time, a unique identifier, and whether the system made or changed it? */
  hidden_mark?: YesNo;
  /** Is there a free public tool, yours or somebody else's that you lead users to, that takes an upload or a link and tells whether a picture, video or sound was made or changed by your system? */
  free_tool?: YesNo;
  /** How many different users in a month did the company's public social network, file-sharing service, messaging service for more than 100 people at once, or search engine have at most in the last 12 months (0 if there is none)? Internet access and phone services do not count. */
  sites_users?: Amount;
  /** Does the platform detect data about the origin of content, show users whether it was made by AI or by a camera, let them inspect the data, and leave the data in place? */
  shows_origin?: YesNo;
  /** On how many days was the rule broken? */
  mark_days?: Amount;
  /** On what day was the system, or its latest substantial change, released? */
  released?: DateText;
  /** Is the only purpose of the system security and integrity, the operation of aircraft in the national airspace, or national security or defense for a federal agency only? */
  special_use?: YesNo;
  /** Does the company's website describe the training data: sources or owners, purpose, amount and types, copyrights, whether bought or licensed, personal and aggregate data, cleaning, when collected, when first used, synthetic data? */
  data_page?: YesNo;
}

export interface CaGenerativeAiAnswers {
  /** the company is a covered provider under the AI Transparency Act */
  provider: boolean;
  /** the company must put a hidden mark into every picture, video and sound that its system makes */
  mark_content: Verdict;
  /** the company must offer a free tool that recognizes what its system made */
  offer_tool: Verdict;
  /** the platform must find and show where content comes from */
  show_origin: Verdict;
  /** the civil penalty under the AI Transparency Act for one kind of violation */
  mark_fine: number;
  /** the company must publish what data trained the system */
  describe_training: Verdict;
}

/** Software in hiring and promotion in California (California, United States). Leave out what is not known; never guess. */
export interface CaHiringFacts {
  /** For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)? */
  on_day?: DateText;
  /** How many people does the company employ in all, everywhere, part-timers included? */
  employees?: Amount;
  /** What was the company's gross revenue in the last full calendar year, worldwide and without affiliates? */
  revenue?: Money;
  /** What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year? */
  group_revenue?: Money;
  /** Does software score, rank, sort or recommend applicants, or employees for a promotion? */
  scores_people?: YesNo;
  /** Does software score, rank, sort or recommend employees when it comes to dismissal, discipline, training, pay or other terms of their work? */
  judges_staff?: YesNo;
  /** How much does the software's result count: is it one thing among others, does it count above any other single thing, is it the only thing, or can it overrule what people concluded? */
  weight?: "one thing among others" | "above any other single thing" | "the only thing" | "one thing among others that can overrule the people";
  /** Before the decision, does a person who understands the software, and can decide otherwise, look at the result and at other information? */
  real_review?: YesNo;
  /** Was notice given, before the software was used, that it is used in the decision (to the person, or prominently where people apply)? */
  told_before?: YesNo;
  /** Did the decision go against the person: did they not get the job, promotion, loan, home, insurance or service, get clearly worse terms, or lose what they had? */
  lost?: YesNo;
  /** Does the company do business in California for profit (a nonprofit: no), and does it decide why and how personal data are used, alone or with others (rather than only working on data for a customer)? */
  in_business?: YesNo;
  /** Of how many people or households in California does the company buy, sell or share personal data in a year, each counted once for all three together? Selling means for money or anything else of value; sharing means for advertising across sites, even without money. Data that it only collects and uses itself, gives to a service provider under a contract, or passes on because the person asked do not count. */
  traded?: Amount;
  /** What percentage of the company's yearly revenue comes from selling personal data, or sharing them for advertising (in whole percent, rounded down: 49.9 is 49)? */
  trade_percent?: Amount;
  /** On what day did the company get the request (to delete, to correct, to know)? The day of receipt itself is not counted, and the time runs from then, even if checking who asks takes longer. */
  asked_on?: DateText;
  /** What does the person ask for? To delete or correct data, or to know or get a copy of what the company has: to delete, correct or know (45 calendar days). To opt out of the sale or sharing of data, or to limit the use of sensitive data: to stop a use of the data (15 business days, and no confirmation). */
  request_kind?: "to delete, correct or know" | "to stop a use of the data";
  /** Did the company tell the person within 45 calendar days of the request that it needs more time, and why? A notice after the 45 days, or one without a reason: no. Being late without a word: no. */
  told_longer?: YesNo;
  /** On what day did the company answer: do what was asked, or refuse and say why (or today's date, if it still has not)? A mere confirmation of receipt is no answer. */
  answered_on?: DateText;
  /** After how many business days did the company confirm that it got the request (not calendar days; the first business day after the request is 1)? */
  confirm_days?: Amount;
  /** Only for a request to stop the sale, the sharing or the use of sensitive data: after how many business days did the company stop (the first business day after the day of the request is 1; if it still has not, count to today)? In a table: workdays(request + 1, stop), with the columns of the two days. */
  stop_days?: Amount;
  /** How many violations were there (often one for each person affected)? */
  privacy_violations?: Amount;
  /** Were the violations intentional, or did they concern the data of children who the company knew were under 16? */
  aggravated?: YesNo;
  /** Is the job, or the person, in California? */
  ca_person?: YesNo;
  /** Does the software put people at a disadvantage by race, color, ancestry, national origin, religion, sex, gender, sexual orientation, pregnancy, marital status, disability, medical condition, age from 40 or another protected class, also through something closely tied to one of these such as an accent, without a business necessity that no milder tool would serve? */
  worse_off?: YesNo;
  /** Are applications, selection criteria, scores and the software's other data (also data used to adapt it) kept for four years from the record or the decision, whichever is later? */
  ca_kept?: YesNo;
  /** Is the software used only to assess whether applicants can do the job (hiring, not promotion), or only to assign work or set pay; and does it work for that, without unlawful discrimination? Promotion, demotion, suspension or dismissal: no. */
  only_ability?: YesNo;
  /** Can the person easily appeal the decision to a human who understands the software, looks at what the person submits and has the power to change it? */
  appeal?: YesNo;
  /** Can the person ask for a decision without the software, in at least two ways (for a company that works online: one of them a form linked in the notice)? */
  opt_out?: YesNo;
}

export interface CaHiringAnswers {
  /** the revenue above which the privacy act applies */
  ccpa_line: number;
  /** the privacy act applies to the company */
  ccpa_business: boolean;
  /** the last day for the answer */
  answer_by: string;
  /** the last day to tell the person that the company needs more time */
  extend_by: string;
  /** the days by which the answer came too late */
  answer_late: number;
  /** the company must confirm the request within 10 business days */
  confirm_request: Verdict;
  /** the company must answer the request in time */
  answer_request: Verdict;
  /** the company must stop the use of the data within 15 business days */
  stop_use: Verdict;
  /** the highest fine for these violations */
  privacy_fine: number;
  /** the State's civil rights rules on such software apply */
  fair_employment: boolean;
  /** the software decides in place of a human */
  admt: boolean;
  /** the privacy agency's rules on automated decisions apply */
  admt_rules: boolean;
  /** the employer must not use software that discriminates */
  ca_no_bias: Verdict;
  /** the employer must keep the software's data for four years */
  ca_keep: Verdict;
  /** the company must give notice before the use, with the right to opt out and to ask how it works */
  ca_pre_use: Verdict;
  /** the company must let the person opt out of the software */
  ca_opt_out: Verdict;
}

/** Side projects and inventions of employees (California, United States). Leave out what is not known; never guess. */
export interface CaInventionsFacts {
  /** Does the employment agreement say that inventions belong, or must be assigned, to the employer? */
  clause?: YesNo;
  /** Was every part of it done on the employee's own time? */
  own_time?: YesNo;
  /** Was it done without the employer's laptop, accounts, tools, offices and confidential information, at every step? */
  own_means?: YesNo;
  /** When the idea came up or first worked, was it related to what the employer does, or to research or development it was doing or could show it was planning? */
  related?: YesNo;
  /** Did it come out of any work that the employee did for the employer? */
  from_work?: YesNo;
  /** When the agreement was signed, did the employer say in writing that it does not cover inventions protected by section 2870? */
  told_in_writing?: YesNo;
  /** On what day was the agreement signed? */
  signed_on?: DateText;
}

export interface CaInventionsAnswers {
  /** the invention is protected by section 2870 */
  protected: boolean;
  /** the assignment clause can reach the invention */
  clause_reaches: boolean;
  /** the employer must say in writing that protected inventions are not covered */
  notify: Verdict;
}

/** Family and medical leave in California (California, United States). Leave out what is not known; never guess. */
export interface CaLeaveFacts {
  /** For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)? */
  on_day?: DateText;
  /** How many people does the company employ in all, everywhere, part-timers included? */
  employees?: Amount;
  /** What was the company's gross revenue in the last full calendar year, worldwide and without affiliates? */
  revenue?: Money;
  /** What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year? */
  group_revenue?: Money;
  /** How many people does the employer have within 75 miles of this person's workplace, part-timers included (for remote work: of the office from which they get their work)? */
  near_50?: Amount;
  /** On what day did this person start at the employer? If they left and came back, the earlier time counts too, unless the break lasted seven years or more: give a start that is earlier by that time. */
  hired_on?: DateText;
  /** On what day does the leave begin? */
  leave_from?: DateText;
  /** Is this leave for a new child, and does it begin directly after the same person's leave for disability from the pregnancy or the birth? */
  after_pregnancy?: YesNo;
  /** If this leave follows directly on a pregnancy leave: on what day did the pregnancy leave begin? */
  pregnancy_from?: DateText;
  /** How many hours did this person really work for the employer in the 12 months before the leave? If the leave for a new child follows directly on a pregnancy leave, take the 12 months before the first day of the PREGNANCY leave, not before the leave for the child. Overtime counts; vacation, holidays, sick days and earlier leave do not. */
  hours_worked?: Amount;
  /** What is the leave for? A new child: birth, adoption or foster placement, only within a year after it. A serious illness needs hospital care or continuing treatment; a cold does not count. A dependent child is a grown one who cannot care for themself because of a disability; a parent is one by birth or who raised the person; a chosen person is a blood relative or somebody who is like family. */
  why?: "a new child" | "a serious illness of the employee" | "a serious illness of a minor or dependent child, a parent or the spouse" | "a serious illness of a grown child, a parent-in-law, sibling, grandparent, grandchild, domestic partner or chosen person" | "a disability from pregnancy or childbirth";
  /** How many weeks of family or medical leave did this person already take in these 12 months (new child, own serious illness, care for any relative or chosen person), leaving out the weeks of disability from pregnancy or childbirth? (if some was taken in single days or hours, the law leave_left works out what is left) In weeks. */
  used_state?: Amount;
  /** How many weeks did this person already take in these 12 months for a new child, their own serious illness, pregnancy or childbirth, or the serious illness of a minor or dependent child, a parent or the spouse? Leave out care for anybody else. In weeks. */
  used_federal?: Amount;
  /** How many weeks did this person already take for disability from this pregnancy or birth (not the weeks for bonding with the child)? In weeks. */
  used_pregnancy?: Amount;
  /** For how many weeks in all is this person unable to work because of pregnancy, childbirth or a related condition, as the doctor says (not the weeks for bonding)? In weeks. */
  disabled_weeks?: Amount;
  /** How many weeks of leave does this person ask for? (If it is more than the protected weeks, the employer must still grant those.) In weeks. */
  asked_weeks?: Amount;
  /** Does the employer grant the leave and guarantee the same or a comparable job afterwards? */
  leave_ok?: YesNo;
}

export interface CaLeaveAnswers {
  /** the weeks left under the Family Rights Act */
  state_weeks: number;
  /** the day before which the twelve months lie in which the 1,250 hours are counted */
  hours_until: string;
  /** the first day of the twelve months in which the 1,250 hours are counted */
  hours_since: string;
  /** the weeks left under the federal act */
  federal_weeks: number;
  /** the weeks left of pregnancy leave */
  pregnancy_weeks: number;
  /** the weeks of leave during which the job is protected */
  protected_weeks: number;
  /** the last protected day if all of these weeks are taken in one piece */
  leave_until: string;
  /** the weeks that somebody who gives birth has in all: first the pregnancy leave, then the leave for the new child */
  birth_and_child_weeks: number;
  /** the employer must grant the leave and keep the job */
  grant_leave: Verdict;
}

/** Contracts not to compete (California, United States). Leave out what is not known; never guess. */
export interface NoncompeteFacts {
  /** After the person leaves, does the contract stop them from any kind of work: for a competitor, in a business of their own, or for certain clients? A mere duty to keep secrets: no. */
  restrains?: YesNo;
  /** Is the restraint narrow, for example short or limited to a few clients? */
  narrow?: YesNo;
  /** Is it part of an employment contract or a condition of the job? */
  employment?: YesNo;
  /** Was it agreed when the person sold a business with its goodwill, all of their share in it, or all or nearly all assets (or all shares) of a division or subsidiary; is it limited to the area where that business was carried on; and does the buyer, or whoever took over from the buyer, still carry on a like business there? Selling only some shares, or getting stock options: no. */
  business_sold?: YesNo;
  /** Was it agreed when, or in expectation that, a partnership ended or a partner left; is it limited to the area where the partnership did business; and does another partner, or whoever took over from one, still carry on a like business there? */
  partnership?: YesNo;
  /** Was it agreed by a member of an LLC when, or in expectation that, the LLC ended or the member's share ended; is it limited to the area where the LLC did business; and does another member, or whoever took over from one, still carry on a like business there? */
  company_member?: YesNo;
  /** Is the employer trying to enforce it, for example with a letter or a lawsuit? */
  enforced?: YesNo;
}

export interface NoncompeteAnswers {
  /** an exception for business owners applies */
  excepted: boolean;
  /** the restraint is void */
  void: boolean;
  /** the employer must not put the restraint in the contract */
  not_include: Verdict;
  /** the employer must not try to enforce the restraint */
  not_enforce: Verdict;
}

/** Overtime in a California workweek (California, United States). Leave out what is not known; never guess. */
export interface CaOvertimeFacts {
  /** How many hours were worked on day 1 of the employer's own workweek (often Sunday or Monday; not any seven days in a row)? Work on a holiday, short paid rest breaks and meals worked through count; unpaid meal breaks and days off, paid or not, do not. A shift past midnight is split where the employer's workday begins. 0 if none. In hours. */
  day_1?: Amount;
  /** How many hours were worked on day 2 of the workweek? (0 if none; time off is not work, paid or not) In hours. */
  day_2?: Amount;
  /** How many hours were worked on day 3 of the workweek? (0 if none; time off is not work, paid or not) In hours. */
  day_3?: Amount;
  /** How many hours were worked on day 4 of the workweek? (0 if none; time off is not work, paid or not) In hours. */
  day_4?: Amount;
  /** How many hours were worked on day 5 of the workweek? (0 if none; time off is not work, paid or not) In hours. */
  day_5?: Amount;
  /** How many hours were worked on day 6 of the workweek? (0 if none; time off is not work, paid or not) In hours. */
  day_6?: Amount;
  /** How many hours were worked on day 7 of the workweek? (0 if none; time off is not work, paid or not) In hours. */
  day_7?: Amount;
  /** What is the regular rate of pay per hour (commissions, shift premiums and bonuses for output spread over the hours included; two rates in one week: all pay at the two rates divided by all hours)? Leave out a bonus of a fixed amount, which has a question of its own. For somebody on a salary who is owed overtime: the weekly salary divided by 40, however many hours were worked. */
  pay_rate?: Money;
  /** Was there a bonus of a fixed amount for this week that does not grow with the hours or the output, such as $100 for attendance or for a weekend shift? How much ($0 if none; gifts, bonuses at the employer's free choice, and tips do not count)? */
  flat_bonus?: Money;
  /** How much was paid for the work of this week in all, before deductions (without repaid expenses, tips, a flat bonus, pay for time off and the extra hour for a missed break)? */
  week_paid?: Money;
}

export interface CaOvertimeAnswers {
  /** the employee worked on all seven days of the workweek */
  every_day: boolean;
  /** the time worked on a seventh day of work */
  seventh_day_hours: number;
  /** the time worked on the last day when it is not a seventh day of work */
  ordinary_7: number;
  /** the first eight hours of day 1 */
  within_8_1: number;
  /** the time beyond twelve hours on day 1 */
  beyond_12_1: number;
  /** the first eight hours of day 2 */
  within_8_2: number;
  /** the time beyond twelve hours on day 2 */
  beyond_12_2: number;
  /** the first eight hours of day 3 */
  within_8_3: number;
  /** the time beyond twelve hours on day 3 */
  beyond_12_3: number;
  /** the first eight hours of day 4 */
  within_8_4: number;
  /** the time beyond twelve hours on day 4 */
  beyond_12_4: number;
  /** the first eight hours of day 5 */
  within_8_5: number;
  /** the time beyond twelve hours on day 5 */
  beyond_12_5: number;
  /** the first eight hours of day 6 */
  within_8_6: number;
  /** the time beyond twelve hours on day 6 */
  beyond_12_6: number;
  /** the first eight hours of day 7 */
  within_8_7: number;
  /** the time beyond twelve hours on day 7 */
  beyond_12_7: number;
  /** the time worked in the week */
  week_hours: number;
  /** the time within eight hours a day and not on a seventh day */
  within_daily: number;
  /** the time at the ordinary rate */
  straight_hours: number;
  /** the time at twice the regular rate */
  double_hours: number;
  /** the time at one and one-half times the regular rate */
  half_hours: number;
  /** the time that federal law counts as overtime */
  federal_overtime_hours: number;
  /** the pay due for the week */
  week_due: number;
  /** the part of the pay due that is for overtime hours */
  overtime_due: number;
  /** the pay still owed for the week */
  overtime_owed: number;
  /** the overtime on the flat bonus, on top of the pay due for the week */
  bonus_overtime: number;
  /** the employer must pay the week with overtime */
  pay_overtime: Verdict;
}

/** Private Attorneys General Act: civil penalties and their caps (California, United States). Leave out what is not known; never guess. */
export interface CaPagaFacts {
  /** In how many pay periods did the violation happen, added up over all employees? 40 employees with 26 pay periods each are 1,040; from a list, the sum of its column. Only the year before the notice counts, and the time after it until the violation stopped. If some are paid weekly and others are not, or one part was an isolated event, work out each group by itself and add up. */
  affected_periods?: Amount;
  /** In the five years before the violation, did the state agency or a court find, in a decision issued to this employer, that this practice is unlawful? A complaint, a notice or a settlement: no. */
  found_before?: YesNo;
  /** Would a court find that the employer acted with malice, fraud or oppression? */
  malicious?: YesNo;
  /** Was it one isolated event that did not come back, and that lasted no longer than 30 days in a row and no longer than four pay periods in a row (with weekly pay: four weeks)? */
  isolated?: YesNo;
  /** Is it only a flaw in the pay stubs, where the employee could promptly and easily tell the right figures from the stub alone (for a wrong employer name: was not misled about the employer)? No if there was no stub at all for any of these pay periods. */
  stub_only?: YesNo;
  /** Is it a violation of section 226(a): a pay stub missing, or wrong or silent about pay, hours, rates, piece units, deductions, dates, the employee, or the employer's name and address? */
  stub_law?: YesNo;
  /** Are the employees paid weekly? */
  weekly_pay?: YesNo;
  /** Before the notice or any request for payroll records, had the employer taken all reasonable steps to comply (such as regular audits followed by action, lawful written policies, training and correcting supervisors)? That a violation still happened does not make it no. */
  steps_before?: YesNo;
  /** Within 60 days after getting the notice, did the employer take all reasonable steps to comply from now on (such as starting an audit, lawful policies, training or correcting supervisors)? */
  steps_after?: YesNo;
  /** Did the employer cure the violation: does it now comply, and did it pay every affected employee the wages owed for the three years before the notice, with 7 percent interest, any liquidated damages and lawyers' fees? For pay stubs: free corrected stubs for each period of those three years (for a wrong employer name or address: a written notice of the right one). */
  cured?: YesNo;
}

export interface CaPagaAnswers {
  /** the penalty for repeated or malicious violations applies */
  aggravated: boolean;
  /** the penalty for one employee and one pay period */
  rate: number;
  /** the penalty before any cap */
  sought: number;
  /** the most that a court would normally award */
  most: number;
  /** the share of the penalty that goes to the employees */
  to_employees: number;
}

/** Pay ranges in job postings and salary history (California, United States). Leave out what is not known; never guess. */
export interface PayScaleFacts {
  /** For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)? */
  on_day?: DateText;
  /** How many people does the company employ in all, everywhere, part-timers included? */
  employees?: Amount;
  /** What was the company's gross revenue in the last full calendar year, worldwide and without affiliates? */
  revenue?: Money;
  /** What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year? */
  group_revenue?: Money;
  /** Is the company advertising an open job, itself or through somebody else? */
  posting?: YesNo;
  /** Does the posting itself give the salary or hourly range that the company, in good faith, expects to pay for the job upon hire (a link to it, or a range only on request, is not enough)? */
  range_posted?: YesNo;
  /** Did an applicant for the job, or an employee who holds it, ask for its pay range? An employee who asks about another job without applying: no. */
  asked_for_range?: YesNo;
  /** Was the pay range given to the person who asked? */
  range_given?: YesNo;
  /** Did the company, a recruiter, an agent or a form ask the applicant, or somebody else such as a former employer, about past pay or benefits? (Asking what the applicant wants to earn is allowed: no.) */
  history_sought?: YesNo;
  /** Did the applicant bring up past pay of their own accord, without any prompting? */
  history_volunteered?: YesNo;
  /** Did past pay play a part in whether to make an offer, or in the salary offered? */
  history_used?: YesNo;
  /** Was past pay used only to set the salary, and not to decide whether to hire? */
  only_salary?: YesNo;
  /** Has the company shown that every open posting now has its pay range? */
  all_fixed?: YesNo;
  /** Is this the company's first violation of the pay range rules? */
  first_violation?: YesNo;
}

export interface PayScaleAnswers {
  /** the job posting must give the pay range */
  post_range: Verdict;
  /** the company must give the pay range to whoever asked */
  give_range: Verdict;
  /** the company must not ask what an applicant earned before */
  not_ask_history: Verdict;
  /** the company must not let past pay count */
  not_use_history: Verdict;
  /** the least that the Labor Commissioner can fine for each violation if a fine is ordered */
  least_fine: number;
  /** the most that the Labor Commissioner can fine for each violation */
  most_fine: number;
}

/** Cybersecurity audits and risk assessments under California's privacy rules (California, United States). Leave out what is not known; never guess. */
export interface CaPrivacyAuditsFacts {
  /** For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)? */
  on_day?: DateText;
  /** How many people does the company employ in all, everywhere, part-timers included? */
  employees?: Amount;
  /** What was the company's gross revenue in the last full calendar year, worldwide and without affiliates? */
  revenue?: Money;
  /** What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year? */
  group_revenue?: Money;
  /** Does the company do business in California for profit (a nonprofit: no), and does it decide why and how personal data are used, alone or with others (rather than only working on data for a customer)? */
  in_business?: YesNo;
  /** Of how many people or households in California does the company buy, sell or share personal data in a year, each counted once for all three together? Selling means for money or anything else of value; sharing means for advertising across sites, even without money. Data that it only collects and uses itself, gives to a service provider under a contract, or passes on because the person asked do not count. */
  traded?: Amount;
  /** What percentage of the company's yearly revenue comes from selling personal data, or sharing them for advertising (in whole percent, rounded down: 49.9 is 49)? */
  trade_percent?: Amount;
  /** On what day did the company get the request (to delete, to correct, to know)? The day of receipt itself is not counted, and the time runs from then, even if checking who asks takes longer. */
  asked_on?: DateText;
  /** What does the person ask for? To delete or correct data, or to know or get a copy of what the company has: to delete, correct or know (45 calendar days). To opt out of the sale or sharing of data, or to limit the use of sensitive data: to stop a use of the data (15 business days, and no confirmation). */
  request_kind?: "to delete, correct or know" | "to stop a use of the data";
  /** Did the company tell the person within 45 calendar days of the request that it needs more time, and why? A notice after the 45 days, or one without a reason: no. Being late without a word: no. */
  told_longer?: YesNo;
  /** On what day did the company answer: do what was asked, or refuse and say why (or today's date, if it still has not)? A mere confirmation of receipt is no answer. */
  answered_on?: DateText;
  /** After how many business days did the company confirm that it got the request (not calendar days; the first business day after the request is 1)? */
  confirm_days?: Amount;
  /** Only for a request to stop the sale, the sharing or the use of sensitive data: after how many business days did the company stop (the first business day after the day of the request is 1; if it still has not, count to today)? In a table: workdays(request + 1, stop), with the columns of the two days. */
  stop_days?: Amount;
  /** How many violations were there (often one for each person affected)? */
  privacy_violations?: Amount;
  /** Were the violations intentional, or did they concern the data of children who the company knew were under 16? */
  aggravated?: YesNo;
  /** Of how many people or households in California did the company process personal data in the last calendar year? Everybody whose data it collected, stored or used counts, staff included, not only those whose data it sold. */
  processed?: Amount;
  /** Of how many people in California did it process sensitive data in the last calendar year (Social Security, license, ID or passport numbers; accounts or cards with their passwords; exact location; race, ethnic origin, citizenship or immigration status, religion or beliefs, union membership; mail, email or texts sent to others; genetic or neural data; biometrics to identify people; health, sex life or orientation; anybody known to be under 16)? */
  sensitive?: Amount;
  /** What was, or will be, the company's gross revenue for 2026? */
  revenue_2026?: Money;
  /** What will be the company's gross revenue for 2027? */
  revenue_2027?: Money;
  /** What will be the company's gross revenue for 2028? */
  revenue_2028?: Money;
  /** Does the company do one of these: sell or share personal data; process sensitive data (government ID numbers, passwords, exact location, origin, citizenship, religion, union, private messages, genetic, neural or biometric data, health, sex life, children under 16), except those of its own staff only for pay, benefits, work permits, accommodation or wage reports; let software decide in place of people about loans or accounts, housing, education, jobs or pay, or health care; infer how staff, applicants or students perform or behave by watching them systematically, or something about people from their presence at a clinic, school, shelter, union office, place of worship or the like; use personal data to train software for such decisions or to recognize faces, feelings or identities? */
  risky_use?: YesNo;
  /** On what day did that use begin? */
  use_began?: DateText;
  /** Is there a written risk assessment for that use? */
  assessed?: YesNo;
}

export interface CaPrivacyAuditsAnswers {
  /** the revenue above which the privacy act applies */
  ccpa_line: number;
  /** the privacy act applies to the company */
  ccpa_business: boolean;
  /** the last day for the answer */
  answer_by: string;
  /** the last day to tell the person that the company needs more time */
  extend_by: string;
  /** the days by which the answer came too late */
  answer_late: number;
  /** the company must confirm the request within 10 business days */
  confirm_request: Verdict;
  /** the company must answer the request in time */
  answer_request: Verdict;
  /** the company must stop the use of the data within 15 business days */
  stop_use: Verdict;
  /** the highest fine for these violations */
  privacy_fine: number;
  /** the company needs a cybersecurity audit */
  audit_needed: boolean;
  /** the last day for the first audit report, if the company needs an audit */
  first_audit: string;
  /** the company must have a written risk assessment */
  assess_risk: Verdict;
}

/** The California Consumer Privacy Act (California, United States). Leave out what is not known; never guess. */
export interface CaPrivacyFacts {
  /** For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)? */
  on_day?: DateText;
  /** How many people does the company employ in all, everywhere, part-timers included? */
  employees?: Amount;
  /** What was the company's gross revenue in the last full calendar year, worldwide and without affiliates? */
  revenue?: Money;
  /** What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year? */
  group_revenue?: Money;
  /** Does the company do business in California for profit (a nonprofit: no), and does it decide why and how personal data are used, alone or with others (rather than only working on data for a customer)? */
  in_business?: YesNo;
  /** Of how many people or households in California does the company buy, sell or share personal data in a year, each counted once for all three together? Selling means for money or anything else of value; sharing means for advertising across sites, even without money. Data that it only collects and uses itself, gives to a service provider under a contract, or passes on because the person asked do not count. */
  traded?: Amount;
  /** What percentage of the company's yearly revenue comes from selling personal data, or sharing them for advertising (in whole percent, rounded down: 49.9 is 49)? */
  trade_percent?: Amount;
  /** On what day did the company get the request (to delete, to correct, to know)? The day of receipt itself is not counted, and the time runs from then, even if checking who asks takes longer. */
  asked_on?: DateText;
  /** What does the person ask for? To delete or correct data, or to know or get a copy of what the company has: to delete, correct or know (45 calendar days). To opt out of the sale or sharing of data, or to limit the use of sensitive data: to stop a use of the data (15 business days, and no confirmation). */
  request_kind?: "to delete, correct or know" | "to stop a use of the data";
  /** Did the company tell the person within 45 calendar days of the request that it needs more time, and why? A notice after the 45 days, or one without a reason: no. Being late without a word: no. */
  told_longer?: YesNo;
  /** On what day did the company answer: do what was asked, or refuse and say why (or today's date, if it still has not)? A mere confirmation of receipt is no answer. */
  answered_on?: DateText;
  /** After how many business days did the company confirm that it got the request (not calendar days; the first business day after the request is 1)? */
  confirm_days?: Amount;
  /** Only for a request to stop the sale, the sharing or the use of sensitive data: after how many business days did the company stop (the first business day after the day of the request is 1; if it still has not, count to today)? In a table: workdays(request + 1, stop), with the columns of the two days. */
  stop_days?: Amount;
  /** How many violations were there (often one for each person affected)? */
  privacy_violations?: Amount;
  /** Were the violations intentional, or did they concern the data of children who the company knew were under 16? */
  aggravated?: YesNo;
}

export interface CaPrivacyAnswers {
  /** the revenue above which the privacy act applies */
  ccpa_line: number;
  /** the privacy act applies to the company */
  ccpa_business: boolean;
  /** the last day for the answer */
  answer_by: string;
  /** the last day to tell the person that the company needs more time */
  extend_by: string;
  /** the days by which the answer came too late */
  answer_late: number;
  /** the company must confirm the request within 10 business days */
  confirm_request: Verdict;
  /** the company must answer the request in time */
  answer_request: Verdict;
  /** the company must stop the use of the data within 15 business days */
  stop_use: Verdict;
  /** the highest fine for these violations */
  privacy_fine: number;
}

/** The most punitive damages that survive review (California, United States). Leave out what is not known; never guess. */
export interface CaPunitiveFacts {
  /** Was the harm physical, and not only economic? Serious harm to emotional or mental health counts (Roby, Rubio); distress that only goes with a loss of money does not (Nickerson). */
  pd_physical?: YesNo;
  /** Did the conduct show indifference to, or reckless disregard of, the health or safety of others? */
  pd_safety?: YesNo;
  /** Was the victim financially vulnerable (or, as some courts put it, otherwise dependent)? */
  pd_vulnerable?: YesNo;
  /** Did the conduct involve repeated actions, and not one isolated incident? */
  pd_repeated?: YesNo;
  /** Was the harm the result of intentional malice, trickery or deceit, and not of accident? */
  pd_deceit?: YesNo;
  /** How much did the jury award in compensatory damages? */
  pd_compensatory?: Money;
  /** How much did the jury award in punitive damages? */
  pd_award?: Money;
}

export interface CaPunitiveAnswers {
  /** the highest ratio of punitive to compensatory damages */
  pd_ratio: boolean | number;
  /** the most punitive damages that would survive review */
  pd_most: number;
  /** the punitive damages would be cut */
  pd_cut: boolean;
}

/** Stay-or-pay clauses: paying back a bonus or training when you leave (California, United States). Leave out what is not known; never guess. */
export interface CaStayOrPayFacts {
  /** On what day was the contract with the pay-back clause made? */
  made_on?: DateText;
  /** Does the contract make the worker pay because the job ends: pay back money, a loan that then falls due or is collected again, a fee for quitting, replacement, retraining or visa costs, or damages for lost profit? A debt that is owed whether or not the job ends: no. */
  pay_on_leaving?: YesNo;
  /** What would the worker have to pay back? A bonus: money such as a sign-on or retention bonus that does not depend on performance. Tuition: only for a degree from an accredited outside school that is useful elsewhere and not required for the job. An apprenticeship: only one approved by the State's Division of Apprenticeship Standards. A loan for a home: also for renting one. Training, a bootcamp, visa costs, a performance bonus or a fee for quitting: something else. */
  kind?: "a bonus that is not tied to performance" | "tuition for a transferable degree" | "a state-approved apprenticeship" | "a government loan or grant program" | "a loan for a home" | "paid time off taken before it was earned" | "something else";
  /** Are the pay-back terms in a document separate from the employment contract (for paid time off: separate, and shown when the worker asked for the time)? */
  separate_paper?: YesNo;
  /** Was the worker told of the right to ask a lawyer, and how many business days did the employer give for it before signing (0 if not told)? Leave out weekends and holidays; the time offered counts, even if the worker signed sooner. */
  lawyer_days?: Amount;
  /** Does interest build up on the amount to pay back? */
  charges_interest?: YesNo;
  /** How many months must the worker stay, counted from the day the money was received? In months. */
  retention?: Amount;
  /** How many full months had passed since the money was received when the job ended? A month only begun does not count here, so it is 0 during the first month. To judge a clause before anybody leaves, take the last full month before the amount goes down. In months. */
  served?: Amount;
  /** How much was paid to or for the worker in all (the whole bonus or tuition, not the part still owed)? */
  received?: Money;
  /** How much does the contract say must be paid back on that day? Work it out by the contract's own schedule (for example 1/24 less for every month begun, or for every full month). */
  demanded?: Money;
  /** Could the worker have chosen to receive the bonus only at the end of the period, with nothing to pay back? */
  may_defer?: YesNo;
  /** Did the worker choose to leave, or were they dismissed for misconduct? (no: laid off or dismissed for another reason; to judge a clause before anybody leaves: yes only if it asks for money in these two cases alone) */
  left_by_choice?: YesNo;
  /** Does the contract demand the money back even if the worker is dismissed without misconduct? */
  even_if_dismissed?: YesNo;
  /** For tuition: did the employer require the degree for the job? */
  condition_of_job?: YesNo;
  /** For tuition: did the contract state the amount to pay back before the worker agreed, and is it no more than what the employer paid? */
  stated_amount?: YesNo;
  /** Only for paid time off taken before it was earned: how many hours of it must be paid back? */
  advance_hours?: Amount;
  /** What did the clause cost the worker ($0 if nothing yet)? */
  worker_damage?: Money;
}

export interface CaStayOrPayAnswers {
  /** what must be paid back is no more than the share of the period that is left */
  in_proportion: boolean;
  /** the most that a contract of 2027 or later may ask back by full months if the period is 6 or 12 or 18 or 24 months */
  most_back: number;
  /** the amount that a contract of 2027 or later asks back beyond the most allowed */
  asked_too_much: number;
  /** one of the exceptions for pay-back clauses applies */
  allowed: boolean;
  /** the employer must not put this pay-back clause in the contract */
  no_clause: Verdict;
  /** the pay-back clause is void */
  clause_void: boolean;
  /** what each worker can claim in court */
  worker_award: number;
}

/** Pay stubs and payroll records (California, United States). Leave out what is not known; never guess. */
export interface CaWageStatementFacts {
  /** For how many pay periods in the last year (count back from the day of the claim, for this one employee) was the pay stub missing, or was one of these missing or wrong: gross and net pay; total hours (not needed for exempt staff on a salary); each hourly rate with its hours; piece rates and units; deductions; the dates of the period; the employee's name and the last four digits of the Social Security number or an employee number; the employer's legal name and address? */
  bad_stubs?: Amount;
  /** Was there no stub, or could a reasonable person not work out the right figures from the stub alone? */
  hard_to_tell?: YesNo;
  /** Did the employer know the facts that made the stubs wrong (rather than an isolated clerical mistake)? */
  knowing?: YesNo;
  /** Did the employer have a reasonable, good-faith belief that its pay stubs complied with the law? */
  good_faith?: YesNo;
  /** How much did the wrong stubs cost the employee ($0 if nothing can be shown)? */
  actual_damages?: Money;
  /** Did the employee ask for payroll records (pay, hours, pay stubs: 21 days) or for the personnel file (performance, training, grievances: 30 days)? If for both, ask Eagle once for each. */
  records_kind?: "payroll records" | "personnel file";
  /** Only for a personnel file: if both sides agreed in writing on a later day, how many calendar days after the request is it (30 without such an agreement; more than 35 does not count)? In days. */
  file_days?: Amount;
  /** On what day did the employer get the request? For payroll records it can be oral or in writing; for the personnel file it must be in writing. */
  records_asked?: DateText;
  /** On what day were they given (or today's date, if they still are not)? Eagle counts calendar days, not working days, and does not count the day of the request. */
  records_given?: DateText;
}

export interface CaWageStatementAnswers {
  /** the penalty owed to the employee for wrong pay stubs */
  stub_penalty: number;
  /** the last day to give the records */
  records_due: string;
  /** the days by which the records came too late */
  records_late: number;
  /** the employer must give the payroll records within 21 days */
  give_records: Verdict;
  /** the employer must give the personnel file within 30 days or the days agreed on */
  give_file: Verdict;
  /** the penalty for giving the records late */
  records_penalty: number;
}

/** One day of work in California: overtime, breaks, being sent home early or called in again (California, United States). Leave out what is not known; never guess. */
export interface CaWorkdayFacts {
  /** How long did you work on that day in all, a second call to work included, without unpaid meal breaks? Short paid rest breaks count as work; a shift past midnight is split where the employer's workday begins. In hours. */
  worked?: Amount;
  /** How many hours were you scheduled to work on that day, or do you usually work? Leave out a second call to work. (0 if you were told in time not to come and did not go) In hours. */
  planned?: Amount;
  /** If you were sent home early: was it because of a threat to people or property, advice of the authorities, a failure of power, water, gas or sewers, a natural disaster or another cause outside the employer's control? Few customers or little work: no. */
  outside_cause?: YesNo;
  /** If the day was cut short: did you yourself ask to leave, for example because you were ill? Sent home by the employer: no. */
  own_wish?: YesNo;
  /** Did you have to come in a second time on the same day, after you had been let go: called back to work, or to a training or a meeting? A meal break in between is no second time. */
  second_call?: YesNo;
  /** If you had to come in a second time on that day: how long did you work then? (It is part of the time worked on the day.) In hours. */
  second_worked?: Amount;
  /** Could you take 30 minutes off, free of all duty and of being on call, before the end of your fifth hour of work? Yes also if you were free to take it and chose not to; no if the break was shorter, later, interrupted by work or missing (whether one was due is for the law to say). */
  meal_1?: YesNo;
  /** Did you and the employer agree to skip the first meal break? */
  meal_1_waived?: YesNo;
  /** Could you take a second 30 minutes off, free of all duty, before the end of your tenth hour of work? Yes also if you were free to take it and chose not to; no if it was shorter, later, interrupted by work or missing. */
  meal_2?: YesNo;
  /** Did you and the employer agree to skip the second meal break? */
  meal_2_waived?: YesNo;
  /** How many paid rest breaks of at least ten minutes could you take, free of all duty (also those that you chose not to take)? Leave out the meal breaks. */
  rests?: Amount;
  /** What is your regular rate of pay per hour (with bonuses that are earned by work; on a salary: the weekly salary divided by 40)? */
  day_rate?: Money;
  /** Did the employer split the day with an unpaid break of more than an hour for its own needs, not at your wish and not a meal break (somebody who lives at the workplace: no)? */
  split_shift?: YesNo;
  /** Only for a split shift: what is the minimum wage per hour on that day at the place of work (the higher of the State's and the city's)? */
  least_hour?: Money;
  /** How much were you paid for the day, before deductions, extra pay for missed breaks included, without tips and repaid expenses? */
  day_paid?: Money;
}

export interface CaWorkdayAnswers {
  /** the time at the ordinary rate */
  day_straight: number;
  /** the time at twice the rate */
  day_double: number;
  /** the time at one and one-half times the rate */
  day_half: number;
  /** the number of meal breaks that the day requires */
  meals_due: number;
  /** the number of rest breaks that the day requires */
  rests_due: number;
  /** a meal break was missing */
  meal_missed: boolean;
  /** a rest break was missing */
  rest_missed: boolean;
  /** the hours of extra pay for missing breaks */
  premium_hours: number;
  /** the time worked on the first coming */
  first_worked: number;
  /** the hours paid without work for being sent home early the first time */
  first_short: number;
  /** the hours paid without work because the second call to work was shorter than two hours */
  second_short: number;
  /** the hours of reporting time pay */
  reporting_hours: number;
  /** the hours to be paid for the day, worked or not */
  paid_hours: number;
  /** the extra pay for missing breaks */
  premium_pay: number;
  /** the extra pay for missing meal breaks, one hour of pay for the day */
  meal_premium: number;
  /** the extra pay for missing rest breaks, one hour of pay for the day */
  rest_premium: number;
  /** the pay for the hours of the day */
  work_pay: number;
  /** the pay for the first coming to work */
  first_pay: number;
  /** the pay for the second call to work, on top of the pay for the first */
  second_pay: number;
  /** the pay due for the day */
  day_due: number;
  /** the pay still owed for the day */
  day_short: number;
  /** the extra pay for a split shift, on top of the pay due for the day */
  split_premium: number;
  /** the employer must pay what is due for the day */
  pay_the_day: Verdict;
}

/** Employee or contractor in California (California, United States). Leave out what is not known; never guess. */
export interface CaWorkerStatusFacts {
  /** Is the worker free from the company's control and direction in how the work is done, both in the contract and in fact? */
  free_hand?: YesNo;
  /** Is the work outside the company's usual business (a plumber for a software company: yes; a software developer for a software company: no)? */
  outside_business?: YesNo;
  /** Does the worker already run an independent business of this kind (own clients, advertising, a license or a company)? Being allowed to start one, or a contract that calls them independent: not enough. */
  own_trade?: YesNo;
  /** Is it a contract between two businesses (a sole proprietor counts); a listed professional service (creative marketing, human resources administration, travel agent, graphic design, grant writing, fine art, enrolled tax agent, payment processing agent, photography or video but not for films, writing, translating, editing, illustrating, content for publications, licensed beauty work, a master class, appraisal, forestry; not software); personal feedback on products or ideas for a data aggregator; or none of these? If two fit, take the one whose conditions are met. */
  relation?: "a business for another business" | "a listed professional service" | "feedback for a data aggregator" | "none of these";
  /** Are all twelve conditions met: no control; services to the company itself, not to its customers (unless staff of the other business do the work under its own name and it regularly has other clients); a written contract with the price and the day of payment; a business license if the city requires one; a place of business of its own (a home counts); an established business of the same kind; free to serve others; advertised to the public; own tools; negotiates rates; sets hours and place; no contractor's license needed for the work? */
  b2b_all?: YesNo;
  /** Are all six conditions met: a place of business of their own (a home counts); a business license if required; sets or negotiates rates; sets hours; does such work for others or offers it; uses independent judgment? Photographers, writers, editors and content creators also need a written contract with the rate and the time of payment (for all but photographers also the rights to the work), must not replace an employee who did the same work at the same volume, must not work mainly at the company's place, and must be free to work for others. Marketing must be original and creative, human resources work intellectual and varied. */
  six_all?: YesNo;
  /** Is the person free in what the feedback says, does it need their own judgment, and may they refuse tasks without any penalty? */
  feedback_free?: YesNo;
  /** Is the person there only to complete individual tasks (labelling, rating by a rule book), and not to give personal feedback? */
  only_tasks?: YesNo;
  /** Who has the right to control how the work is done? (the company: points to an employee) */
  bo_control?: "points to a contractor" | "neutral" | "points to an employee";
  /** Is the worker in a distinct occupation or business of their own (contractor), or not (employee)? */
  bo_distinct?: "points to a contractor" | "neutral" | "points to an employee";
  /** Is the work part of the regular business of the company (employee), or not (contractor)? */
  bo_regular?: "points to a contractor" | "neutral" | "points to an employee";
  /** Who provides the tools and the place of work: the company (employee) or the worker (contractor)? */
  bo_tools?: "points to a contractor" | "neutral" | "points to an employee";
  /** Is the worker paid by time (employee) or by the job (contractor)? */
  bo_payment?: "points to a contractor" | "neutral" | "points to an employee";
  /** How many workers in this position did the company treat as contractors although it knew that they were employees (0 if it did not know)? */
  wilful_count?: Amount;
  /** Is this a pattern or practice: done again and again or as a policy, not once or by chance? */
  pattern?: YesNo;
}

export interface CaWorkerStatusAnswers {
  /** the company passes the ABC test */
  abc_met: boolean;
  /** the older test of Borello decides */
  old_test: boolean;
  /** a court would find an employee under Borello */
  borello_employee: boolean | number;
  /** the worker is an employee under the Labor Code */
  ca_employee: boolean;
  /** the lowest civil penalty for knowingly treating these employees as contractors */
  misclass_least: number;
  /** the highest civil penalty for knowingly treating these employees as contractors */
  misclass_most: number;
}

/** Artificial intelligence and surveillance at work (California, United States). Leave out what is not known; never guess. */
export interface CaWorkplaceAiFacts {
  /** For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)? */
  on_day?: DateText;
  /** How many people does the company employ in all, everywhere, part-timers included? */
  employees?: Amount;
  /** What was the company's gross revenue in the last full calendar year, worldwide and without affiliates? */
  revenue?: Money;
  /** What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year? */
  group_revenue?: Money;
  /** Is it a decision to discipline or dismiss an employee? Hiring, promotion, pay or the assignment of work: no. */
  discipline?: YesNo;
  /** How much did the decision rest on a score, ranking, classification or recommendation by software? A calculator, spreadsheet or database that only holds facts: none. */
  reliance?: "none" | "one thing among others" | "the main basis" | "the only basis";
  /** Did a person check the output against the data behind it or other information, such as evaluations, the personnel file, the work itself, peer reviews or witnesses? */
  human_check?: YesNo;
  /** Did that person confirm that the output was accurate, complete and not misleading? */
  borne_out?: YesNo;
  /** Did the employee get, together with the decision, a separate written notice in plain words that software was the main basis, that a human confirmed it, whom to contact also to see their own data, and that retaliation is forbidden? */
  notice_given?: YesNo;
  /** Did the employee ask which of their data the software used? */
  data_asked?: YesNo;
  /** Did the employer give a meaningful description of the employee's own data that the software used? */
  data_described?: YesNo;
  /** Is software used to infer an employee's race, religion, national origin, sex, gender, sexual orientation, marital status, age, disability, medical condition or other status that the Fair Employment and Housing Act protects? */
  infers_status?: YesNo;
  /** Is software used to predict who will use their legal rights (organizing, complaints, leave), and to act against them? */
  predicts_rights?: YesNo;
  /** Is there a union contract that clearly and explicitly waives these rules, sets pay and conditions, and gives protection from management by algorithm? All three are needed. */
  waived?: YesNo;
  /** Is the use required by, or reasonably necessary under, a federal law or a binding federal contract about developing aircraft, or products or services for national security, military, space or defense? */
  defense?: YesNo;
  /** Does the company use an AI tool on employees that recognizes, infers or predicts how they feel? */
  reads_emotions?: YesNo;
  /** Is that tool used to ensure safety (for example, to see that a machine operator is in distress)? */
  for_safety?: YesNo;
  /** Does the company use an AI tool on employees that collects neural data (measurements of brain or nerve activity)? */
  reads_brains?: YesNo;
  /** Does any camera, microphone, tracker or other tool monitor employees inside a bathroom at work? No for: a check only of who goes in and out; a device that the employee brings along by choice; a required badge or alarm without sound, video or AI; smoke detectors. */
  bathroom_watch?: YesNo;
  /** Is that monitoring directed by a court order? */
  court_order?: YesNo;
  /** How many violations were there (for example, how many decisions)? */
  violations?: Amount;
}

export interface CaWorkplaceAiAnswers {
  /** the rules on automated decisions apply on this day */
  in_force: boolean;
  /** software is the main or only basis of the decision */
  mainly_software: boolean;
  /** the employer must not let software alone discipline or dismiss */
  not_alone: Verdict;
  /** a person must confirm the decision with other information */
  corroborate: Verdict;
  /** the employer must tell the employee in writing that software was the main basis */
  tell_employee: Verdict;
  /** the employer must describe the employee's data that the software used */
  describe_data: Verdict;
  /** the employer must not use software to infer a protected status */
  not_infer_status: Verdict;
  /** the employer must not use software to predict and punish the use of legal rights */
  not_predict_rights: Verdict;
  /** the employer must not use artificial intelligence to read emotions or brain data of employees */
  no_emotions: Verdict;
  /** the employer must not monitor employees in a bathroom */
  no_bathroom: Verdict;
  /** the civil penalty for breaking the rules on automated decisions */
  ads_fine: number;
}

/** Criminal records in hiring (San Francisco, California, United States). Leave out what is not known; never guess. */
export interface SfFairChanceFacts {
  /** How many people does the employer have in all, owners included, everywhere? */
  staff_everywhere?: Amount;
  /** How many of them are employees (leave out owners who are not employed)? */
  state_staff?: Amount;
  /** For how many hours a week is the work done in San Francisco? In hours. */
  job_in_city?: Amount;
  /** Does a law (for example a securities or child care rule) require a criminal record check for this job, or bar people with such a record from it? A policy of the company or of a client: no. */
  check_required?: YesNo;
  /** Had the employer made a conditional offer of the job before it asked about or looked at the record? */
  offered?: YesNo;
  /** Did the employer ask about the criminal record (on a form, in an interview), search for it or get a report? Only asking for consent to a later check: no. */
  asked_record?: YesNo;
  /** How long ago was the person sentenced (not: the offense or the release)? In years, or in months when it is close to seven years: 7 years and a few days are 85 months. In years. */
  record_age?: Amount;
  /** Does the job involve services to, or authority over, minors or dependent adults, or care, support or supervision of people of 65 or older (serving older customers does not count)? */
  with_vulnerable?: YesNo;
  /** Is what the person did no longer a crime today (for example possession of a little cannabis)? */
  now_legal?: YesNo;
  /** Does the employer refuse the person, wholly or partly because of the record (for an employee also: dismiss or not promote)? */
  refused?: YesNo;
  /** Did the employer look, for this person, at how serious the conviction is, how it relates to the duties of this job, how long ago it was, and what shows rehabilitation or a mistake in the record? A blanket rule: no. */
  weighed?: YesNo;
  /** On what day did the applicant get the written warning that the employer means to refuse because of the record? */
  warned_on?: DateText;
  /** How many whole calendar days lay between the written warning of a refusal and the final refusal, neither of these two days counted (warning on the 1st, refusal on the 9th: 7; in a table: refusal - warning - 1)? In days. */
  calendar_wait?: Amount;
  /** How many whole business days (without weekends and holidays) lay between the warning and the final refusal, neither of these two days counted (in a table: workdays(warning + 1, refusal - 1))? In days. */
  working_wait?: Amount;
  /** How many applicants or employees did the same mistake touch (for example everybody who filled in the form)? */
  applicants?: Amount;
  /** How many violations has the City found against this employer before? */
  earlier?: Amount;
  /** On which day did the violation happen, or would it happen (for example the day on which the applicant was asked about the record; for a violation that goes on, its last day so far)? */
  violated_on?: DateText;
}

export interface SfFairChanceAnswers {
  /** the City's rules on criminal records apply */
  city_applies: boolean;
  /** the State's rules on criminal records apply */
  state_applies: boolean;
  /** the employer may ask about the record only after a conditional offer */
  offer_first: Verdict;
  /** the conviction may not be used at all */
  too_old: boolean;
  /** the employer must not refuse because of this conviction */
  not_use_old: Verdict;
  /** the employer must weigh the record against the duties of the job before it refuses */
  weigh_it: Verdict;
  /** the employer must wait five business days after the warning */
  wait_state: Verdict;
  /** the employer must wait seven days after the warning */
  wait_city: Verdict;
  /** the first day on which the City lets the employer refuse for good */
  refuse_from: string;
  /** the number of violations when one mistake touches many applicants */
  violation_count: number;
  /** the most that the City can fine for each applicant if one of its rules was broken */
  fine_each: number;
  /** the most that the City can fine for the mistake if it broke one of its rules */
  fine_in_all: number;
}

/** Flexible work for caregivers in San Francisco (San Francisco, California, United States). Leave out what is not known; never guess. */
export interface SfFlexibleWorkFacts {
  /** For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)? */
  on_day?: DateText;
  /** How many people does the company employ in all, everywhere, part-timers included? */
  employees?: Amount;
  /** What was the company's gross revenue in the last full calendar year, worldwide and without affiliates? */
  revenue?: Money;
  /** What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year? */
  group_revenue?: Money;
  /** Is this person a main carer for a child under 18 for whom they have parental responsibility; or for a spouse, domestic partner, child, parent, sibling, grandparent or grandchild who is 65 or older or has a serious health condition (hospital care or continuing treatment)? An aunt, cousin or friend: no. */
  care_for?: YesNo;
  /** How many hours a week does this person work in San Francisco, counting remote work if the employer has an office there? In hours. */
  flex_hours?: Amount;
  /** How many months had this person worked for the employer on the day of the request? In months. */
  served?: Amount;
  /** On what day did this person ask for the arrangement (orally or in writing)? */
  asked_on?: DateText;
  /** On what day did the employer answer in writing (or today's date, if it has not)? A talk or an oral answer does not count. */
  answered_on?: DateText;
  /** Did the employer agree to the arrangement? */
  granted?: YesNo;
  /** Before refusing or withdrawing, did the employer look for another arrangement together with this person, in good faith? */
  talked?: YesNo;
  /** Would the arrangement cause significant expense or operational difficulty, given the employer's size and resources: costs (lost productivity, hiring, retraining, transfers), harm to customers, work that colleagues cannot take over, or too little work at the times or places asked for? A mere preference for people in the office: no. */
  hardship?: YesNo;
  /** On what day did the employee ask in writing for the refusal to be reconsidered? */
  review_asked_on?: DateText;
  /** On what day did both sides meet about the request to reconsider? */
  met_on?: DateText;
  /** How many days of written notice did the employer give before withdrawing an arrangement? In days. */
  revoke_notice?: Amount;
}

export interface SfFlexibleWorkAnswers {
  /** the employee has a right to a flexible or predictable arrangement */
  flex_right: boolean;
  /** the last day for the written answer */
  answer_by: string;
  /** the days by which the written answer came too late */
  answer_late_days: number;
  /** the last day for the employee to ask for a review of the refusal */
  review_by: string;
  /** the last day for the meeting about the review */
  meet_by: string;
  /** the last day for the final written decision after the meeting */
  decide_by: string;
  /** the employer must answer in writing within 21 days */
  answer_in_time: Verdict;
  /** the employer may refuse only after a search for another arrangement and only for undue hardship */
  grant_or_show: Verdict;
  /** the employer may withdraw the arrangement only for undue hardship, after a search for another one, and with 14 days of written notice */
  warn_before_end: Verdict;
}

/** What a growing company in San Francisco has to have in place (San Francisco, California, United States). Leave out what is not known; never guess. */
export interface SfGrowingCompanyFacts {
  /** For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)? */
  on_day?: DateText;
  /** How many people does the company employ in all, everywhere, part-timers included? */
  employees?: Amount;
  /** What was the company's gross revenue in the last full calendar year, worldwide and without affiliates? */
  revenue?: Money;
  /** What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year? */
  group_revenue?: Money;
  /** How many people work for the company in an average week of the quarter? Count everybody everywhere: part-timers, temps, managers, owners who are paid for work, and people of companies in the same group. */
  weekly_persons?: Amount;
  /** Is it a nonprofit corporation? */
  nonprofit?: YesNo;
  /** How many hours a week does this person work in San Francisco, on average over the part of the quarter in which they were employed? Work from their own home in the City and trips with stops there count; work from a home elsewhere and driving through do not. In hours. */
  city_hours_week?: Amount;
  /** How many calendar days had passed from the hire to the end of the quarter in question? Earlier time counts if they came back within a year. In days. */
  days_since_hire?: Amount;
  /** For how many hours in San Francisco was this person paid in the first month of the quarter (full time on a salary: 40 a week; of vacation, holidays and sick leave the same share as of the work in the City)? Leave out all hours before the first day of the month that begins 90 days or more after the hire. In hours. */
  month_1?: Amount;
  /** For how many hours in San Francisco was this person paid in the second month of the quarter (count as for the first month; 0 if it lies before that day)? In hours. */
  month_2?: Amount;
  /** For how many hours in San Francisco was this person paid in the third month of the quarter (count as for the first month; 0 if it lies before that day)? In hours. */
  month_3?: Amount;
  /** On what day does the quarter end (March 31, June 30, September 30 or December 31)? */
  quarter_ends?: DateText;
  /** Does this person make company policy at their own discretion; hire, discipline, assign or direct staff with independent judgment, not as routine; or handle labor relations policy in confidence? A title alone, or carrying out policy: no. */
  manages?: YesNo;
  /** What is this person's yearly pay, commissions included, without overtime, gifts and bonuses that the employer is free to give (for part of a year: the pay for a whole year)? */
  yearly_pay?: Money;
  /** Is this person eligible for Medicare or TRICARE (enrolled or not)? Medi-Cal does not count. */
  on_medicare?: YesNo;
  /** Does this person get health care through another employer (their own second job, or as a spouse, domestic partner, child or dependent), and did they freely sign the City's own waiver form, which lasts one year and which they have not taken back? Insurance bought privately, Medi-Cal or a county program: no. */
  waived_care?: YesNo;
  /** How much did the company spend on this person's health care for the quarter (its part of medical, dental and vision premiums, payments to a health savings account or to the City)? Leave out money that it can get back, the employee's part, extra wages or cash for declining, insurance that was offered and declined, workers' compensation, Medicare and other payments the law requires, and its own administration. */
  care_spent?: Money;
  /** Does the company make a generative AI system that the public in California can use, for free or for money, or change one substantially (fine-tuning that changes what it can do counts)? Only using somebody else's system, or making one only for affiliated companies: no. */
  makes_genai?: YesNo;
  /** How many visitors or users does the company's generative AI system have in a month (the largest one, if there are several)? This matters only for days before September 30, 2026. */
  system_users?: Amount;
  /** Can the system make or change pictures, video or sound? Only cropping, resizing, brightness or color, sharpening, converting or removing noise: no. */
  makes_media?: YesNo;
  /** Is the product only a video game without content from users? */
  only_games?: YesNo;
  /** Does everything that the system makes or changes in pictures, video or sound carry a hidden mark, as far as technically feasible, that is very hard to remove and tells (itself or by a link) the maker, the system and version, the time, a unique identifier, and whether the system made or changed it? */
  hidden_mark?: YesNo;
  /** Is there a free public tool, yours or somebody else's that you lead users to, that takes an upload or a link and tells whether a picture, video or sound was made or changed by your system? */
  free_tool?: YesNo;
  /** How many different users in a month did the company's public social network, file-sharing service, messaging service for more than 100 people at once, or search engine have at most in the last 12 months (0 if there is none)? Internet access and phone services do not count. */
  sites_users?: Amount;
  /** Does the platform detect data about the origin of content, show users whether it was made by AI or by a camera, let them inspect the data, and leave the data in place? */
  shows_origin?: YesNo;
  /** On how many days was the rule broken? */
  mark_days?: Amount;
  /** On what day was the system, or its latest substantial change, released? */
  released?: DateText;
  /** Is the only purpose of the system security and integrity, the operation of aircraft in the national airspace, or national security or defense for a federal agency only? */
  special_use?: YesNo;
  /** Does the company's website describe the training data: sources or owners, purpose, amount and types, copyrights, whether bought or licensed, personal and aggregate data, cleaning, when collected, when first used, synthetic data? */
  data_page?: YesNo;
  /** Does the company do business in California for profit (a nonprofit: no), and does it decide why and how personal data are used, alone or with others (rather than only working on data for a customer)? */
  in_business?: YesNo;
  /** Of how many people or households in California does the company buy, sell or share personal data in a year, each counted once for all three together? Selling means for money or anything else of value; sharing means for advertising across sites, even without money. Data that it only collects and uses itself, gives to a service provider under a contract, or passes on because the person asked do not count. */
  traded?: Amount;
  /** What percentage of the company's yearly revenue comes from selling personal data, or sharing them for advertising (in whole percent, rounded down: 49.9 is 49)? */
  trade_percent?: Amount;
  /** On what day did the company get the request (to delete, to correct, to know)? The day of receipt itself is not counted, and the time runs from then, even if checking who asks takes longer. */
  asked_on?: DateText;
  /** What does the person ask for? To delete or correct data, or to know or get a copy of what the company has: to delete, correct or know (45 calendar days). To opt out of the sale or sharing of data, or to limit the use of sensitive data: to stop a use of the data (15 business days, and no confirmation). */
  request_kind?: "to delete, correct or know" | "to stop a use of the data";
  /** Did the company tell the person within 45 calendar days of the request that it needs more time, and why? A notice after the 45 days, or one without a reason: no. Being late without a word: no. */
  told_longer?: YesNo;
  /** On what day did the company answer: do what was asked, or refuse and say why (or today's date, if it still has not)? A mere confirmation of receipt is no answer. */
  answered_on?: DateText;
  /** After how many business days did the company confirm that it got the request (not calendar days; the first business day after the request is 1)? */
  confirm_days?: Amount;
  /** Only for a request to stop the sale, the sharing or the use of sensitive data: after how many business days did the company stop (the first business day after the day of the request is 1; if it still has not, count to today)? In a table: workdays(request + 1, stop), with the columns of the two days. */
  stop_days?: Amount;
  /** How many violations were there (often one for each person affected)? */
  privacy_violations?: Amount;
  /** Were the violations intentional, or did they concern the data of children who the company knew were under 16? */
  aggravated?: YesNo;
  /** How much computing power went, or will go, into training your largest model, in units of 10^24 operations, rounded up (10^26 is 100, anything above it at least 101)? Count the first training run, fine-tuning and reinforcement learning, and the training of a model from somebody else that you built on. */
  compute?: Amount;
  /** Is the company about to release a new frontier model, or a substantially changed version of one, to others? */
  deploying?: YesNo;
  /** Did something like this happen: death or injury from stolen weights or from a loss of control; harm from a catastrophic risk come true (such as a cyberattack by the model with more than $1 billion of damage); or a model that, outside of a test, deceived its developer to get around its controls in a way that shows a clearly greater catastrophic risk? */
  incident?: YesNo;
  /** Is there an imminent risk that somebody dies or is seriously injured? */
  imminent?: YesNo;
  /** How many hours after the company learned of the incident did it report it (or: how many hours have passed)? In hours. */
  report_after?: Amount;
  /** How many violations of the same act were there before? */
  earlier_violations?: Amount;
  /** Has the company written and published a frontier AI framework, and does it follow it? It must cover standards, thresholds for catastrophic risk, mitigations, review before release, outside evaluators, updates, security of the weights, safety incidents, internal governance and risks of internal use. */
  ca_framework?: YesNo;
  /** Is a transparency report (or a model card with the same content) published before or together with the release? It must give the company's website, a way to contact it, the release date, languages, kinds of output, intended uses and restrictions; from a company with more than $500 million of yearly revenue, affiliates included, also its risk assessments, their results and the part of outside evaluators. */
  ca_report?: YesNo;
  /** Does the company send the Office of Emergency Services a summary of its assessments of catastrophic risk from internal use, every three months or on another reasonable schedule that it told the Office in writing? */
  ca_summary?: YesNo;
  /** Does the company have employees whose job is to assess, manage or address the risk of critical safety incidents? */
  safety_staff?: YesNo;
  /** Did these employees get a clear notice of their rights to report dangers and violations: a poster at every workplace, with the same for new and remote staff, or once a year in writing with a confirmation from each? */
  ca_rights_notice?: YesNo;
  /** Is there an internal way for them to report anonymously, with a monthly update on what happens? */
  ca_channel?: YesNo;
  /** On which day did the company discover the incident? */
  ca_found_on?: DateText;
  /** Do recruiters look at criminal records only after a conditional offer? */
  late_checks?: YesNo;
  /** Does the company hold a job open for up to 12 weeks of family or medical leave? */
  leave_policy?: YesNo;
  /** Does every job posting show the pay range, also those through recruiters and job sites? */
  ranges_shown?: YesNo;
  /** Does the company spend at least the City's hourly rate on health care for each employee who works 8 or more hours a week in the City and was hired 90 or more days ago? */
  care_program?: YesNo;
  /** Does the company answer caregivers' requests for flexible work in writing within 21 days? */
  flex_policy?: YesNo;
  /** Does the company file the pay data report with the State's Civil Rights Department each May? */
  pay_data?: YesNo;
  /** Does the company grant paid leave in a public health emergency? */
  emergency_policy?: YesNo;
  /** Can the company answer people's requests about their personal data within 45 days? */
  requests_ready?: YesNo;
}

export interface SfGrowingCompanyAnswers {
  /** the company is a large business */
  care_large: boolean;
  /** the company is a medium-sized business */
  care_medium: boolean;
  /** the yearly pay above which managers are left out */
  manager_figure: number;
  /** the employee is covered by the health care ordinance */
  care_covered: boolean;
  /** the health care spending for one paid hour */
  care_rate: number;
  /** the paid time that counts in the quarter */
  payable_hours: number;
  /** the health care spending required for the employee in the quarter */
  care_due: number;
  /** the last day for the health care spending of the quarter */
  spend_by: string;
  /** the company must spend the required amount on health care for the employee */
  spend_on_care: Verdict;
  /** the health care spending that is missing for the quarter */
  care_missing: number;
  /** the most that the City can fine the company for this employee and quarter */
  care_penalty: number;
  /** the spending for a quarter if everybody works full time in the City */
  full_house: number;
  /** the company is a covered provider under the AI Transparency Act */
  provider: boolean;
  /** the company must put a hidden mark into every picture, video and sound that its system makes */
  mark_content: Verdict;
  /** the company must offer a free tool that recognizes what its system made */
  offer_tool: Verdict;
  /** the platform must find and show where content comes from */
  show_origin: Verdict;
  /** the civil penalty under the AI Transparency Act for one kind of violation */
  mark_fine: number;
  /** the company must publish what data trained the system */
  describe_training: Verdict;
  /** the revenue above which the privacy act applies */
  ccpa_line: number;
  /** the privacy act applies to the company */
  ccpa_business: boolean;
  /** the last day for the answer */
  answer_by: string;
  /** the last day to tell the person that the company needs more time */
  extend_by: string;
  /** the days by which the answer came too late */
  answer_late: number;
  /** the company must confirm the request within 10 business days */
  confirm_request: Verdict;
  /** the company must answer the request in time */
  answer_request: Verdict;
  /** the company must stop the use of the data within 15 business days */
  stop_use: Verdict;
  /** the highest fine for these violations */
  privacy_fine: number;
  /** the company is a developer of a frontier model */
  frontier_developer: boolean;
  /** the company is a large developer of a frontier model */
  large_developer: boolean;
  /** the California act is in force */
  ca_frontier_on: boolean;
  /** the company must publish and follow a framework for the risks of its frontier models under California law */
  ca_publish_framework: Verdict;
  /** the company must publish a transparency report with the release under California law */
  ca_publish_report: Verdict;
  /** the company must send California a summary of the risks of internal use every three months */
  ca_send_summary: Verdict;
  /** the last day for the first report of the incident in California */
  ca_report_by: string;
  /** the time for the first report of the incident in California */
  ca_report_time: number;
  /** the company must report the incident in time under California law */
  ca_report_incident: Verdict;
  /** the company must tell its safety staff about their right to speak up */
  ca_tell_staff: Verdict;
  /** the company must give its safety staff an anonymous way to report dangers */
  ca_open_channel: Verdict;
  /** the highest civil penalty for one violation in California */
  ca_frontier_fine: number;
  /** criminal records may be looked at only after a conditional offer */
  need_late_checks: Verdict;
  /** the company must hold jobs open for family and medical leave */
  need_leave: Verdict;
  /** every job posting must show the pay range */
  need_ranges: Verdict;
  /** the company must spend the City's rate on health care */
  need_care: Verdict;
  /** the company must answer requests for flexible work */
  need_flex: Verdict;
  /** the company must file the yearly pay data report */
  need_pay_data: Verdict;
  /** the company must grant the City's leave in a public health emergency */
  need_emergency: Verdict;
  /** the company must be able to answer requests about personal data */
  need_requests: Verdict;
  /** the City's health care spending in a year if everybody works full time in the City */
  care_bill: number;
}

/** Health Care Security Ordinance (San Francisco, California, United States). Leave out what is not known; never guess. */
export interface SfHealthCareFacts {
  /** For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)? */
  on_day?: DateText;
  /** How many people does the company employ in all, everywhere, part-timers included? */
  employees?: Amount;
  /** What was the company's gross revenue in the last full calendar year, worldwide and without affiliates? */
  revenue?: Money;
  /** What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year? */
  group_revenue?: Money;
  /** How many people work for the company in an average week of the quarter? Count everybody everywhere: part-timers, temps, managers, owners who are paid for work, and people of companies in the same group. */
  weekly_persons?: Amount;
  /** Is it a nonprofit corporation? */
  nonprofit?: YesNo;
  /** How many hours a week does this person work in San Francisco, on average over the part of the quarter in which they were employed? Work from their own home in the City and trips with stops there count; work from a home elsewhere and driving through do not. In hours. */
  city_hours_week?: Amount;
  /** How many calendar days had passed from the hire to the end of the quarter in question? Earlier time counts if they came back within a year. In days. */
  days_since_hire?: Amount;
  /** For how many hours in San Francisco was this person paid in the first month of the quarter (full time on a salary: 40 a week; of vacation, holidays and sick leave the same share as of the work in the City)? Leave out all hours before the first day of the month that begins 90 days or more after the hire. In hours. */
  month_1?: Amount;
  /** For how many hours in San Francisco was this person paid in the second month of the quarter (count as for the first month; 0 if it lies before that day)? In hours. */
  month_2?: Amount;
  /** For how many hours in San Francisco was this person paid in the third month of the quarter (count as for the first month; 0 if it lies before that day)? In hours. */
  month_3?: Amount;
  /** On what day does the quarter end (March 31, June 30, September 30 or December 31)? */
  quarter_ends?: DateText;
  /** Does this person make company policy at their own discretion; hire, discipline, assign or direct staff with independent judgment, not as routine; or handle labor relations policy in confidence? A title alone, or carrying out policy: no. */
  manages?: YesNo;
  /** What is this person's yearly pay, commissions included, without overtime, gifts and bonuses that the employer is free to give (for part of a year: the pay for a whole year)? */
  yearly_pay?: Money;
  /** Is this person eligible for Medicare or TRICARE (enrolled or not)? Medi-Cal does not count. */
  on_medicare?: YesNo;
  /** Does this person get health care through another employer (their own second job, or as a spouse, domestic partner, child or dependent), and did they freely sign the City's own waiver form, which lasts one year and which they have not taken back? Insurance bought privately, Medi-Cal or a county program: no. */
  waived_care?: YesNo;
  /** How much did the company spend on this person's health care for the quarter (its part of medical, dental and vision premiums, payments to a health savings account or to the City)? Leave out money that it can get back, the employee's part, extra wages or cash for declining, insurance that was offered and declined, workers' compensation, Medicare and other payments the law requires, and its own administration. */
  care_spent?: Money;
}

export interface SfHealthCareAnswers {
  /** the company is a large business */
  care_large: boolean;
  /** the company is a medium-sized business */
  care_medium: boolean;
  /** the yearly pay above which managers are left out */
  manager_figure: number;
  /** the employee is covered by the health care ordinance */
  care_covered: boolean;
  /** the health care spending for one paid hour */
  care_rate: number;
  /** the paid time that counts in the quarter */
  payable_hours: number;
  /** the health care spending required for the employee in the quarter */
  care_due: number;
  /** the last day for the health care spending of the quarter */
  spend_by: string;
  /** the company must spend the required amount on health care for the employee */
  spend_on_care: Verdict;
  /** the health care spending that is missing for the quarter */
  care_missing: number;
  /** the most that the City can fine the company for this employee and quarter */
  care_penalty: number;
  /** the spending for a quarter if everybody works full time in the City */
  full_house: number;
}

/** Minimum wage in San Francisco (San Francisco, California, United States). Leave out what is not known; never guess. */
export interface SfMinimumWageFacts {
  /** On what day was the work done? The City's rate changes every July 1 and the State's every January 1: ask separately for work before and after such a day. */
  wage_day?: DateText;
  /** If the work was done before 2023: did the employer have 25 or fewer employees then? (The State's minimum wage was lower for them until the end of 2022.) */
  few_employees?: YesNo;
  /** How many hours did this person work in San Francisco in that week, at home in the City included (two hours are enough for the City's rate)? In hours. */
  city_week?: Amount;
  /** How many hours of work is it about (all hours paid at this rate too low; parts such as 7.5 are fine)? If the person worked two hours or more in San Francisco in that week, count only the hours in the City: hours elsewhere do not get the City's rate. In hours. */
  wage_hours?: Amount;
  /** How much was paid per hour? Leave out tips and overtime premiums; for a salary or a day rate, divide the pay by the hours really worked. */
  wage_paid?: Money;
  /** Did the employer act in good faith, and did it have reasonable grounds to believe that it paid enough? Both are needed. */
  wage_good_faith?: YesNo;
  /** For how many calendar days were these wages overdue: from the day after the payday to the day before they were paid in full (or to today, if they still are not)? In days. */
  days_unpaid?: Amount;
}

export interface SfMinimumWageAnswers {
  /** the State's minimum wage */
  state_minimum: number;
  /** the City's minimum wage */
  city_minimum: number;
  /** the lowest wage allowed for one hour */
  minimum: number;
  /** the employer must pay at least the minimum wage */
  pay_minimum: Verdict;
  /** the wages still owed */
  wage_short: number;
  /** the same amount again as damages */
  wage_double: number;
  /** the penalty that the City can add for the employee, before its yearly adjustment for inflation */
  wage_fine: number;
  /** what the employee can get in all: the wages, the same amount again, and the City's penalty */
  wage_total: number;
}

/** Paid parental leave in San Francisco (San Francisco, California, United States). Leave out what is not known; never guess. */
export interface SfParentalLeaveFacts {
  /** For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)? */
  on_day?: DateText;
  /** How many people does the company employ in all, everywhere, part-timers included? */
  employees?: Amount;
  /** What was the company's gross revenue in the last full calendar year, worldwide and without affiliates? */
  revenue?: Money;
  /** What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year? */
  group_revenue?: Money;
  /** Does the State pay this person paid family leave to bond with a new child (birth, adoption or foster placement, within the first year)? Benefits for disability from pregnancy or for care of a sick relative: no. */
  bonding?: YesNo;
  /** How many calendar days lie between the first day of work for this employer and the first day of the leave (not only the days worked)? In days. */
  tenure?: Amount;
  /** On what day does the leave start: the first day for which the State pays family leave for the child (after a birth, the time off for disability comes before it and does not count)? */
  leave_starts?: DateText;
  /** How many hours a week does this person work in San Francisco (if it varies: the average of the last three months before the leave, without weeks on leave)? In hours. */
  week_in_city?: Amount;
  /** How many hours a week does this person work for the employer in all (averaged in the same way)? In hours. */
  week_in_all?: Amount;
  /** What is this person's normal gross pay for one week (if it varies: the average of the last three months before the leave, without weeks on leave)? */
  weekly_pay?: Money;
  /** How much does the State itself pay this person a week for the leave (see the Notice of Computation; not what the employer adds)? */
  state_benefit?: Money;
  /** What is the State's maximum weekly benefit for the year in which the leave starts? 2023 and 2024: $1,620; 2025: $1,681; 2026: $1,765; 2027: $1,848. */
  state_maximum?: Money;
  /** Does the employer's own policy already give fully paid parental leave for at least as many weeks as the State pays? */
  own_policy?: YesNo;
  /** Did this person sign the City's form (it lets the employer use up to two weeks of vacation, and asks for repayment if they quit within 90 days after the leave)? */
  agreed?: YesNo;
  /** How much does the employer add each week during the leave? */
  topped_up?: Money;
  /** How many days after the end of the leave does this person quit? In days. */
  quits_after?: Amount;
}

export interface SfParentalLeaveAnswers {
  /** the time that the employee must have worked there */
  needed_tenure: number;
  /** the employer must top up the State's parental leave */
  top_up_due: boolean;
  /** the highest weekly benefit that the State publishes for the year in which the leave starts */
  published_maximum: number;
  /** the weekly pay up to which the two payments together reach the full wage */
  pay_cap: number;
  /** the pay that the employer must add in a week */
  top_up: number;
  /** the pay that the employer adds if the State pays for all eight weeks */
  top_up_eight_weeks: number;
  /** the employer must add this pay during the leave */
  add_pay: Verdict;
  /** the employee must repay the added pay if the employer asks */
  repay: boolean;
}

/** Schedules in chain stores (San Francisco, California, United States). Leave out what is not known; never guess. */
export interface SfSchedulesFacts {
  /** How many retail stores does the chain have worldwide, this one included (restaurants and bars count)? */
  stores?: Amount;
  /** Does the store share at least two standard features with the others (goods, storefront, decor and colors, uniforms, signs, name or trademark), so that the Planning Code calls it formula retail? */
  standard_look?: YesNo;
  /** How many people work for this employer in its stores of that name in San Francisco, part-timers and temps included (not only in this store, and not those of other owners)? */
  city_staff?: Amount;
  /** What happened to the shift: did the employer move it, cancel it or add it, or was the person on call and in the end not called in? (On call and called in, or a change that the person asked for: nothing. On call and told at some time that nobody is needed: on call and not called in, with the hours of notice.) */
  shift_event?: "nothing" | "moved, cancelled or added" | "on call and not called in";
  /** How many hours before the start of the shift was the person told of the change, or told that the on-call shift is off (seven days are 168 hours; on call and told nothing: 0)? In hours. */
  shift_notice?: Amount;
  /** How long was the shift, as it was planned? In hours. */
  shift_length?: Amount;
  /** Was the reason one of these: a threat to staff or property, or advice of the authorities; a failure of power, water, gas or sewers; a natural disaster or another cause outside the employer's control that stopped the work; a colleague on that shift who was ill, on vacation or off on less than seven days' notice, came late or not at all, or was fired, sent home or told to stay home as discipline; mandatory overtime; a swap between two employees, or a wish of the employee? Few customers, little work, a late delivery or no reason: no. */
  shift_excuse?: YesNo;
  /** What is the person's regular hourly pay? */
  shift_rate?: Money;
  /** How much extra was paid for the change, apart from the pay for hours really worked? */
  shift_paid?: Money;
}

export interface SfSchedulesAnswers {
  /** the store is a chain store under the ordinance */
  chain: boolean;
  /** the hours of extra pay for the change */
  extra_hours: number;
  /** the extra pay for the change */
  extra_pay: number;
  /** the extra pay still owed for the change */
  extra_short: number;
  /** the employer must pay for the change of the schedule */
  pay_change: Verdict;
}

/** Paid sick leave in San Francisco (San Francisco, California, United States). Leave out what is not known; never guess. */
export interface SfSickLeaveFacts {
  /** How many full hours has this person worked in San Francisco for this employer since being hired (or since the balance was last zero)? Overtime counts, time off does not. Somebody exempt from overtime: 40 a week, or their normal week if it is shorter. Rehired within a year: count from the first hire. */
  city_worked?: Amount;
  /** How many full hours has this person worked in California for this employer since then, San Francisco included (counted in the same way)? */
  state_worked?: Amount;
  /** On how many days did this person work in California for this employer within a year from the start? In days. */
  state_days?: Amount;
  /** How many hours of paid sick leave has this person taken since then, in earlier years too? */
  sick_taken?: Amount;
  /** How many of those hours were taken in the current year (the employer's year for sick leave: calendar year or year of employment)? */
  sick_taken_year?: Amount;
  /** Do fewer than ten people work for the employer in a week, part-timers and temps included, wherever they are? */
  fewer_than_ten?: YesNo;
  /** Which calendar day of the employment is it, weekends and days off included (the first day is 1)? In days. */
  employed_for?: Amount;
  /** On what day did this person start to work for the employer? */
  sick_hired?: DateText;
  /** How many hours of paid sick leave does the person want to take now for an allowed reason: their own illness, injury, check-up or treatment; the same for a child, parent (also of the spouse or partner), guardian or ward, spouse, domestic partner, sibling, grandparent, grandchild or a person named for this; domestic violence, sexual assault or stalking; donating an organ or bone marrow? For a holiday or an errand: 0. */
  sick_asked?: Amount;
  /** How many of those hours does the employer pay? */
  sick_given?: Amount;
  /** What is the pay for one hour of sick leave (the regular rate of that week, or total wages without overtime premiums divided by the hours of the last 90 days; for staff exempt from overtime: as for other paid leave)? Never less than the minimum wage. */
  sick_rate?: Money;
  /** Is there a union contract that expressly waives San Francisco's sick leave rules? */
  sick_waived?: YesNo;
}

export interface SfSickLeaveAnswers {
  /** the balance at which the City lets the employer stop */
  city_cap: number;
  /** the hours of sick leave that the City gives */
  city_balance: number;
  /** the hours of sick leave that the State gives */
  state_balance: number;
  /** the hours that the employee may take now under the City's rules */
  city_usable: number;
  /** the hours that the employee may take now under the State's rules */
  state_usable: number;
  /** the hours of paid sick leave that the employee may take now */
  usable: number;
  /** the first day on which sick leave can be taken */
  usable_from: string;
  /** the employer must pay the sick leave that the employee asks for */
  pay_sick: Verdict;
  /** the hours of sick leave wrongly withheld */
  sick_withheld: number;
  /** the hours withheld that the City's rules give */
  city_withheld: number;
  /** the extra payment that the City can order for the employee */
  sick_penalty: number;
}

/** Employee or independent contractor (Fifth Circuit, United States). Leave out what is not known; never guess. */
export interface EmployeeStatusFacts {
  /** Who controls the work: does it point to an employee (the company decides how, when and for what pay) or to a contractor (the worker runs a meaningful part of the business alone)? (Neutral: the facts point both ways, or do not show it.) */
  control?: "typical of a contractor" | "neutral" | "typical of an employee";
  /** Who invested more in the work: the company (employee) or the worker, at a comparable scale (contractor)? Compare what this one worker put in (tools, vehicle, helpers) with what the company put in. (Neutral: about even, or not known.) */
  investment?: "typical of a contractor" | "neutral" | "typical of an employee";
  /** Who decides whether the worker makes a profit or a loss: the company, by setting pay, hours and customers (employee), or the worker, by their own bids, costs and management (contractor)? (Neutral: the facts point both ways, or do not show it.) */
  opportunity?: "typical of a contractor" | "neutral" | "typical of an employee";
  /** Does the work need special skill and initiative in running a business (contractor), or not (employee)? (Neutral: a skilled trade, but little initiative of the worker's own.) */
  skill?: "typical of a contractor" | "neutral" | "typical of an employee";
  /** Is the relationship long, steady and exclusive (employee) or by the project and for several clients (contractor)? Look at how long it lasted and whether the worker in fact worked for others. (Neutral: the facts point both ways, or do not show it.) */
  permanency?: "typical of a contractor" | "neutral" | "typical of an employee";
}

export interface EmployeeStatusAnswers {
  /** the worker is an employee */
  employee: boolean | number;
}

/** Deals with a large stockholder: section 203 (Delaware). Leave out what is not known; never guess. */
export interface DeTakeoverFacts {
  /** Is any voting stock of the company listed on a national securities exchange? */
  listed?: YesNo;
  /** How many holders of record does the voting stock have? (shares held through brokers count by the names in the company's stock ledger, not by the customers behind them) */
  record_holders?: Amount;
  /** Did the company stop being listed, or fall to 2,000 holders or fewer, through steps of the large stockholder itself? */
  caused_by_holder?: YesNo;
  /** Does the original certificate of incorporation say that section 203 does not apply (or have the stockholders later voted so, and has that taken effect)? */
  opted_out?: YesNo;
  /** Does the certificate of incorporation expressly choose to be governed by section 203? */
  opted_in?: YesNo;
  /** What percentage of the voting stock does the holder own, with affiliates and associates, and counting stock that it has a right to buy or an agreement to vote? In percent. */
  share?: Amount;
  /** On which date did the holder first own 15 percent or more through a purchase of its own? (If a step of the company alone lifted it over 15 percent, such as a buyback, that day does not count: give the first day after it on which the holder bought more shares, however few.) */
  crossed_on?: DateText;
  /** Is the holder over 15 percent only because of what the company did alone, such as a buyback, and has it bought no share since? (One more share bought: no.) */
  lifted?: YesNo;
  /** Did the holder pass 15 percent inadvertently and sell enough shares as soon as practicable? */
  accident?: YesNo;
  /** Before the holder reached 15 percent, had the board approved the deal, or the purchase that brought the holder there? */
  board_before?: YesNo;
  /** When the purchase that took the holder over 15 percent was complete: what percentage of the voting stock did it own (leave out stock of directors who are officers, and of some employee plans)? In percent. */
  share_at_close?: Amount;
  /** What does the company, or a subsidiary that it owns by majority, do with the holder? (the ten percent are measured against the market value of all assets of the group or of all outstanding stock; either is enough) */
  kind?: "a merger with the holder" | "a sale of at least ten percent of the assets to the holder" | "new shares, loans or other benefits for the holder" | "a deal in which the holder is treated like everybody else";
  /** On which date does the deal happen? */
  deal_on?: DateText;
  /** Has the board approved the deal at or after that time? */
  board_now?: YesNo;
  /** Did the stockholders vote at a meeting (written consents do not count)? */
  at_meeting?: YesNo;
  /** How many votes of the other stockholders were cast for the deal? (leave out all shares of the holder) */
  votes_for?: Amount;
  /** How many votes do all the other stockholders have together, whether they voted or not? */
  votes_others?: Amount;
  /** How many votes does the holder own now, with affiliates and associates, and with stock that it has a right to buy or an agreement to vote? */
  shares_held?: Amount;
  /** How many votes does all outstanding voting stock have together? */
  shares_voting?: Amount;
}

export interface DeTakeoverAnswers {
  /** the rule applies to the company */
  applies: boolean;
  /** the holder is an interested stockholder */
  interested: boolean;
  /** the deal is a business combination */
  combination: boolean;
  /** the day on which the three years are over */
  free_on: string;
  /** the board and two thirds of the other holders approved, and the holders did so at a meeting */
  two_thirds: boolean;
  /** the votes of the other holders that a deal needs within the three years */
  votes_needed: number;
  /** the voting shares that the holder can still get and stay below fifteen percent */
  shares_free_to_buy: number;
  /** the company must not make this deal with the holder */
  stay_apart: Verdict;
}

/** Changing the certificate of incorporation: who has to vote (Delaware). Leave out what is not known; never guess. */
export interface DeCharterVoteFacts {
  /** What does the amendment change? (a split of the shares turns each share into more shares; the other way round is something else) (for more than one change, ask about each) */
  change?: "more or fewer authorized shares of a class" | "another par value for the shares of a class" | "powers or rights of a class change to its disadvantage" | "a new name only" | "a split of the shares" | "something else";
  /** Is only one class of stock outstanding, without any series (common stock only, no preferred)? */
  one_class?: YesNo;
  /** If the shares are split: do the authorized shares grow at most in proportion to the split? */
  in_step?: YesNo;
  /** Has the board adopted a resolution that sets out the amendment and declares it advisable? */
  board_resolved?: YesNo;
  /** How many votes do all outstanding shares have that may vote (common and preferred together, as converted)? */
  all_votes?: Amount;
  /** How many of them were given for the amendment? (shares that abstained or did not vote stay in the number of all votes, and so work against it) */
  yes_votes?: Amount;
  /** How many votes does the affected class have (for more common stock: all common stock)? */
  class_votes?: Amount;
  /** How many of these were for the amendment? */
  class_yes?: Amount;
  /** Does the certificate say that the number of authorized shares of this class can be changed by the holders of a majority of all stock, irrespective of section 242(b)(2)? */
  charter_waives?: YesNo;
  /** Does the certificate ask for another vote on this, such as that of the preferred stock? */
  extra_vote?: YesNo;
  /** Was that further vote given? */
  extra_given?: YesNo;
}

export interface DeCharterVoteAnswers {
  /** the stockholders have to vote */
  vote_needed: boolean;
  /** the class has to approve by itself */
  class_vote: boolean;
  /** a majority of all votes is for the change */
  all_ok: boolean;
  /** a majority of the class is for the change */
  class_ok: boolean;
  /** the votes of all shares that are still missing */
  votes_missing: number;
  /** the votes of the class that are still missing */
  class_votes_missing: number;
  /** the change is adopted and can be filed */
  adopted: boolean;
}

/** Is the stock or the option validly granted? (Delaware). Leave out what is not known; never guess. */
export interface DeEquityGrantFacts {
  /** What is granted: an option (or warrant), or shares? */
  thing?: "an option or a warrant" | "shares";
  /** Who approved this grant? */
  approved_by?: "the board" | "a person or committee to whom the board gave this power" | "nobody yet: it is only in an offer letter or an email";
  /** Did the board decide at a meeting where a quorum was present and a majority voted for it? */
  at_meeting?: YesNo;
  /** If there was no meeting: has every director in office consented in writing or electronically, also one who gets the grant or who is away? */
  all_signed?: YesNo;
  /** Does the board's resolution set the number, the time and the price (or a clear formula for them)? */
  names_terms?: YesNo;
  /** If the board gave the power to somebody: does its resolution fix the maximum number of shares, the period, and the minimum price? */
  cap_fixed?: YesNo;
  /** Is this grant within those limits? */
  within_cap?: YesNo;
  /** Does the person to whom the board gave the power receive this grant? */
  to_self?: YesNo;
  /** What does the recipient pay for each share, in hundredths of a cent? (1 means $0.0001; for an option: the exercise price; for shares given for property or work: what the board took that to be worth per share, not 0) */
  price?: Amount;
  /** What is the par value of a share, in hundredths of a cent? (1 means $0.0001; 0 if there is no par value) */
  par?: Amount;
  /** How many shares does the grant cover (for several grants at once: all together)? */
  shares_granted?: Amount;
  /** How many authorized shares of that class are neither issued nor reserved for others? (Reserved are: options already granted, SAFEs and notes, warrants, and the common stock into which preferred stock converts. The unused rest of the option pool counts as free for a grant from the pool.) */
  shares_free?: Amount;
}

export interface DeEquityGrantAnswers {
  /** the board has decided in a valid way */
  board_acted: boolean;
  /** the grant has a valid approval */
  approved: boolean;
  /** the price is at least the par value */
  price_enough: boolean;
  /** there are enough authorized shares */
  shares_enough: boolean;
  /** the authorized shares that are missing for the grant */
  shares_short: number;
  /** the grant is valid */
  valid: boolean;
}

/** The yearly franchise tax of a Delaware corporation (Delaware). Leave out what is not known; never guess. */
export interface DeFranchiseTaxFacts {
  /** How many shares does the certificate of incorporation authorize, all classes together, common and preferred? (If the number changed during the year, or the company was formed in it, ask for each period by itself with the figures of that period, and add up the tax for the period.) */
  authorized?: Amount;
  /** How many shares has the company issued (all classes, unvested founder stock and treasury shares included, not counting options and SAFEs)? */
  issued?: Amount;
  /** What were the total assets on Schedule L of Form 1120 for the fiscal year that ended in the tax year (cash included, after depreciation, without taking off debts)? */
  assets?: Money;
  /** What is the par value per share times the number of authorized shares? (10,000,000 shares of $0.0001 make $1,000. If common and preferred stock have different par values: only the common stock here, and the preferred stock in second_shares and second_par.) */
  par_total?: Money;
  /** How many of the authorized shares belong to a second class with another par value per share, such as preferred stock? (0 if all shares have the same par value) */
  second_shares?: Amount;
  /** What is the par value per share of that second class times its authorized shares? ($0 without such a class) */
  second_par?: Money;
  /** Does the annual report state the number of issued shares and the total gross assets? (a report filed or corrected later can still give them) */
  gives_figures?: YesNo;
  /** On December 1 of the tax year, was a class of the company's stock listed on a national stock exchange, and did its latest annual report to the SEC (or a similar foreign agency) show revenue or assets of at least $750,000,000, and the other of at least $250,000,000? */
  large_filer?: YesNo;
  /** Was the complete annual report filed after March 1, or not at all? */
  report_late?: YesNo;
  /** How many months, counting each part of a month as a whole one, has the tax been unpaid after March 1? (Paid by March 1: 0. Paid on March 2 or April 1: 1. Paid on April 2: 2.) */
  months_late?: Amount;
  /** Give the issued shares, the total assets and the par value instead, and leave this out: it follows from them. (It is the total assets divided by the issued shares, or the par value if that is higher, times the authorized shares, class by class, in millions, rounded up.) */
  millions?: Amount;
  /** Only if the company was formed or changed its authorized shares during the tax year: on how many days of that year were these figures in force, the first and the last day counted? (If the tax for the period comes out as a range: ask for the franchise tax of the year first, then give it as tax together with these days.) */
  days_in_force?: Amount;
  /** Is the tax year a leap year (2024 and 2028 are)? */
  leap_year?: YesNo;
  /** How much was the franchise tax for the year before the current one? (The parts that are paid during the current year are worked out from it.) */
  tax_before?: Money;
}

export interface DeFranchiseTaxAnswers {
  /** the number of further blocks of 10,000 shares */
  extra_blocks: number;
  /** the tax by authorized shares before the limit */
  shares_uncapped: number;
  /** the tax by authorized shares */
  shares_tax: number;
  /** the tax by assumed par value before the limits */
  capital_uncapped: number;
  /** the tax by assumed par value with its minimum */
  capital_floor: number;
  /** the tax by assumed par value */
  capital_tax: number;
  /** the lesser of the two */
  lesser_tax: number;
  /** the franchise tax for the year */
  tax: number;
  /** the amount that the figures in the report save */
  saved: number;
  /** the penalty for a late report */
  late_fee: number;
  /** the tax with that penalty */
  tax_and_fee: number;
  /** the interest */
  interest: number;
  /** the amount to pay */
  owed: number;
  /** the tax for the current year must be paid in parts during the year */
  in_parts: boolean;
  /** the charter becomes void */
  void: boolean;
  /** the tax for a part of the year */
  period_tax: number;
  /** the fee for filing the annual report */
  report_fee: number;
  /** the amount to pay with the fee for the annual report */
  bill: number;
  /** the part of the current tax due on June 1 */
  june_part: number;
  /** the part of the current tax due on September 1 and again on December 1 */
  autumn_part: number;
  /** the rest of the tax due on March 1 of the next year */
  march_part: number;
}

/** The right of a stockholder to see books and records (Delaware). Leave out what is not known; never guess. */
export interface DeInspectionFacts {
  /** Who asks: a stockholder of record, the owner of shares that a broker or a voting trust holds, somebody without shares (only options, a SAFE or a note, or shares already sold), or a director? A director who also holds shares is a director only when asking for the work on the board. */
  who?: "a holder of record" | "a person whose shares a broker or a voting trust holds" | "a holder of options, a SAFE or a note only" | "a director";
  /** If the shares are held through a broker or a trust: does the demand include documents that prove the ownership? */
  proof_attached?: YesNo;
  /** Is the demand in writing, does the person affirm it under penalty of perjury, and, if a lawyer or another agent makes it, is a power of attorney or the like attached? */
  written_oath?: YesNo;
  /** Was it sent to the company's registered office in Delaware or its principal place of business? */
  to_right_place?: YesNo;
  /** Is the purpose reasonably related to the person's interest as a stockholder, such as to value the shares or to look into a wrong that there is a credible basis to suspect? (for a director: to the work as a director) */
  good_purpose?: YesNo;
  /** Does the demand describe the purpose and the records with reasonable particularity? */
  particular?: YesNo;
  /** Are the records specifically related to that purpose? */
  related?: YesNo;
  /** What does the person want to see? The cap table is the stock ledger; materials of the board count only if they were given to it for a decision; monthly or quarterly figures, budgets, forecasts and tax returns are other records. If several kinds are wanted, ask about each by itself. */
  wanted?: "the stock ledger or the list of stockholders" | "the charter, the bylaws, and minutes, materials and decisions of the board" | "yearly financial statements, minutes of stockholders and letters to all stockholders" | "a stockholder agreement under section 122(18), or the independence questionnaires of directors and officers" | "emails, messages, contracts and other records";
  /** How many years old are these records, counted back from the demand? (this matters only for yearly financial statements, minutes and consents of stockholders, and letters to them; minutes and materials of the board have no limit of time) In years. */
  age?: Amount;
  /** Does the company lack any of these: minutes and consents of stockholders of the last 3 years, minutes and records of decisions of the board and its committees, or yearly financial statements of the last 3 years (in a listed company also the independence questionnaires)? */
  missing?: YesNo;
  /** Has the person shown a compelling need for exactly these records, and proved by clear and convincing evidence that they are necessary and essential? */
  compelling?: YesNo;
  /** What has the company answered? (if it gives only a part, it refuses the rest) */
  answer?: "it lets the person see the records" | "it refuses" | "it has not answered";
  /** How many business days have passed since the demand was made? (the day of the demand, weekends and holidays do not count) */
  business_days?: Amount;
  /** On what day did the demand reach the company? */
  demanded_on?: DateText;
}

export interface DeInspectionAnswers {
  /** the person counts as a stockholder */
  is_stockholder: boolean;
  /** the demand has the right form */
  form_right: boolean;
  /** the records are among those that the law lists */
  on_the_list: boolean;
  /** the person has a right to see the records */
  may_see: boolean;
  /** the court may order these further records */
  court_may_add: boolean;
  /** the number of days from Monday January 5, 1970 to the demand */
  demand_days: number;
  /** the place of the demand in its week with Monday as 0 */
  demand_weekday: number;
  /** the fifth business day after the demand, if no holiday comes in between */
  reply_by: string;
  /** the person may go to the Court of Chancery now */
  may_sue: boolean;
  /** the company has to prove that the purpose is improper */
  company_must_prove: boolean;
}

/** Deals of a company with its own insiders: section 144 (Delaware). Leave out what is not known; never guess. */
export interface DeInsiderDealFacts {
  /** Who is on the other side of the deal, or gets a benefit from it that the others do not get? A company or fund in which a director or officer is a director, officer, partner, manager or owner, or has another financial interest, counts as theirs; holders who act together by agreement count as one large stockholder. If a director or officer also holds much stock, choose the large stockholder only if they have control (a majority of the votes, the right to name most of the board, or a third of the votes and the power to run the company); otherwise choose the director. */
  insider?: "a director or an officer, or a business of theirs" | "a large stockholder" | "nobody from inside the company";
  /** How many votes does that stockholder hold, with affiliates and associates (or with the others with whom it acts by agreement)? */
  votes_held?: Amount;
  /** How many votes are there in all in the election of directors? */
  votes_all?: Amount;
  /** Does the holder have a right, by contract or otherwise, to have a majority of the board elected at its choice? */
  names_board?: YesNo;
  /** Does the holder also have the power to run the business, for example as chief executive, so that it is as strong as a holder of a majority? */
  runs_company?: YesNo;
  /** Will all or substantially all of the shares of the other stockholders be bought, cancelled or converted? (for a company that is listed or reports to the SEC: is it a going-private transaction under Rule 13e-3?) */
  going_private?: YesNo;
  /** Were the material facts about the deal and the interest of the insider, their part in starting and negotiating it included, disclosed to or already known by all members of the board or committee that decided? */
  disclosed?: YesNo;
  /** Did they decide in good faith and without gross negligence? */
  careful?: YesNo;
  /** Are at least half of all directors disinterested: not a party, no material interest, and no material relationship (family, money, work) with somebody who has one? That the insider nominated or elected a director is not enough to make them interested. */
  most_disinterested?: YesNo;
  /** Did a majority of all disinterested directors on the board (or on the committee) vote for the deal? (those who were absent count in the total) */
  clean_majority?: YesNo;
  /** Did a committee of the board decide? */
  committee?: YesNo;
  /** How many members does the committee have, each of whom the board determined to be disinterested? */
  committee_size?: Amount;
  /** Did the board determine that each member of the committee is disinterested? */
  committee_all_clean?: YesNo;
  /** Had the board expressly given the committee the power to negotiate the deal, or to oversee the negotiation, and to reject it? */
  committee_power?: YesNo;
  /** Did a majority of the votes cast by disinterested stockholders approve the deal? (leave out the shares of the insider and of everybody with an interest in the deal; shares that did not vote do not count at all, but in a tender offer that replaces the vote, shares not tendered count as no) */
  holders_yes?: YesNo;
  /** Were they told the material facts, and free from coercion? */
  holders_informed?: YesNo;
  /** Did the terms of the deal say, when it was submitted to the stockholders, that it needs this vote? */
  conditioned?: YesNo;
  /** Is the deal fair to the company and its stockholders, in how it came about and in its price? (in the end a court decides this) */
  fair?: YesNo;
}

export interface DeInsiderDealAnswers {
  /** the holder is a controlling stockholder */
  controls: boolean;
  /** clean directors have approved the deal in the way the law asks */
  by_directors: boolean;
  /** the other stockholders have approved the deal in the way the law asks */
  by_holders: boolean;
  /** the deal is safe from claims for this conflict of interest */
  safe: boolean;
}

/** Decisions without a meeting in a Delaware corporation (Delaware). Leave out what is not known; never guess. */
export interface DeConsentFacts {
  /** Does the certificate of incorporation forbid the stockholders to act by written consent (common in listed companies)? */
  forbidden?: YesNo;
  /** Is it the yearly election of directors? (filling a single empty seat between yearly meetings is not) */
  electing?: YesNo;
  /** Are all the seats that could be filled at an annual meeting vacant, and does the consent fill all of them? */
  seats_empty?: YesNo;
  /** How many votes do all outstanding shares have that may vote on this? */
  votes_all?: Amount;
  /** How many votes would the decision need at a meeting at which every share is present and votes? (for most matters one more than half of all votes, not of those who answered) */
  votes_needed?: Amount;
  /** How many votes do the holders of record have who signed the consent? (Whoever took it back before enough consents had reached the company does not count.) */
  votes_signed?: Amount;
  /** On which date did the first signed consent reach the company: its registered office in Delaware, its main office, the officer or agent who keeps the minutes, or an electronic system that it named for this? */
  first_delivered?: DateText;
  /** On which date had enough signed consents reached the company? */
  enough_delivered?: DateText;
  /** Does the consent say that it takes effect at a later time or event? */
  dated_ahead?: YesNo;
  /** On which date was that instruction given? */
  given_on?: DateText;
  /** On which date does the consent take effect? */
  effective_on?: DateText;
  /** Has prompt notice gone to the stockholders who did not sign? */
  others_told?: YesNo;
  /** Do the certificate or the bylaws restrict written consents of the board? */
  board_forbidden?: YesNo;
  /** How many directors are in office? (for a decision of a committee: how many members does it have) */
  directors?: Amount;
  /** How many of them consented in writing or by email or an e-signature? */
  directors_signed?: Amount;
}

export interface DeConsentAnswers {
  /** every vote signed */
  everybody: boolean;
  /** enough votes signed */
  enough: boolean;
  /** the votes that still have to sign */
  votes_missing: number;
  /** the last day on which a consent for later can take effect */
  last_effective: string;
  /** the last day for the other consents */
  last_delivery: string;
  /** the consents came in time */
  in_window: boolean;
  /** the stockholders have decided */
  decided: boolean;
  /** the company must promptly tell those who did not sign */
  tell_others: Verdict;
  /** the board has decided */
  board_decided: boolean;
}

/** Millville Dallas Airmotive Plant Job Loss Notification Act (New Jersey, United States). Leave out what is not known; never guess. */
export interface NjWarnFacts {
  /** How many people does the employer employ, in any place, part-timers included? */
  workforce?: Amount;
  /** For how long has the employer operated this place of work? In months. */
  place_years?: Amount;
  /** How many people, part-timers included, lose their jobs at (or reporting to) this place within any 30 days? Count every place of work of the employer in New Jersey together. Do not count people who quit, retired or were dismissed for misconduct, seasonal staff, people who were offered an equal job in New Jersey within 50 miles, or layoffs with a commitment to take them back within 6 months. (Total within any 30 days in a row, which can touch 3 calendar months.) */
  lost_30?: Amount;
  /** How many people, part-timers included, lose their jobs at (or reporting to) this place within any 90 days, all rounds together? Count every place of work of the employer in New Jersey together. Do not count people who quit, retired or were dismissed for misconduct, seasonal staff, people who were offered an equal job in New Jersey within 50 miles, or layoffs with a commitment to take them back within 6 months. (Total within any 90 days in a row, which can touch 4 calendar months.) */
  lost_90?: Amount;
  /** Was it made necessary by a fire, flood, natural disaster, national emergency, war, civil disorder or sabotage, or because a health care facility lost its licence or its place in Medicare and Medicaid? */
  disaster?: YesNo;
  /** Is the work of this place, or of a unit of it, being moved to another location, for good or for a time, in or outside New Jersey? */
  transfer?: YesNo;
  /** Can the employer show that each round has a separate and distinct cause? */
  separate_causes?: YesNo;
  /** How many days of written notice were given before the first job loss? (For the severance pay of one employee: the notice that this employee got.) In days. */
  notice_days?: Amount;
  /** On what day did this employee start? */
  started?: DateText;
  /** On what day does this employee's job end? */
  ended?: DateText;
  /** What is this employee's regular pay for one week (the higher of the last rate and the average over three years)? */
  weekly_pay?: Money;
  /** How much severance does a contract, a policy, a union agreement or any other promise of the employer give? */
  other_severance?: Money;
  /** How much severance has been paid? (Count back pay under the federal WARN Act too, but not wages or vacation pay that were owed anyway.) */
  severance_paid?: Money;
  /** On what day is the written notice given? (For a plan: the day on which you want to give it.) */
  notice_given_on?: DateText;
  /** On what day does the first job end? (The notice must be given 90 days before the first job loss, also for those who leave later.) */
  first_loss_on?: DateText;
}

export interface NjWarnAnswers {
  /** the law on mass layoffs applies */
  triggered: boolean;
  /** severance pay is due when only groups added together reach the number */
  groups_paid: boolean | number;
  /** severance pay is due under this law */
  severance_due: boolean;
  /** the notice that must be given */
  notice_required: number;
  /** the employer must give 90 days of notice */
  give_notice: Verdict;
  /** the full years of employment */
  full_years: number;
  /** the severance pay under this law */
  statutory_severance: number;
  /** the severance pay owed */
  severance_owed: number;
  /** the employer must pay severance pay under this law */
  pay_severance: Verdict;
  /** the job losses that are still possible before the law applies */
  losses_left: number;
  /** the first day on which a job may end if notice is due */
  first_end_day: string;
  /** the last day for the notice if notice is due */
  last_notice_day: string;
}

/** Which AI laws apply to my company? (United States). Leave out what is not known; never guess. */
export interface AiLawsFacts {
  /** For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)? */
  on_day?: DateText;
  /** How many people does the company employ in all, everywhere, part-timers included? */
  employees?: Amount;
  /** What was the company's gross revenue in the last full calendar year, worldwide and without affiliates? */
  revenue?: Money;
  /** What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year? */
  group_revenue?: Money;
  /** How much computing power went, or will go, into training your largest model, in units of 10^24 operations, rounded up (10^26 is 100, anything above it at least 101)? Count the first training run, fine-tuning and reinforcement learning, and the training of a model from somebody else that you built on. */
  compute?: Amount;
  /** Is the company about to release a new frontier model, or a substantially changed version of one, to others? */
  deploying?: YesNo;
  /** Did something like this happen: death or injury from stolen weights or from a loss of control; harm from a catastrophic risk come true (such as a cyberattack by the model with more than $1 billion of damage); or a model that, outside of a test, deceived its developer to get around its controls in a way that shows a clearly greater catastrophic risk? */
  incident?: YesNo;
  /** Is there an imminent risk that somebody dies or is seriously injured? */
  imminent?: YesNo;
  /** How many hours after the company learned of the incident did it report it (or: how many hours have passed)? In hours. */
  report_after?: Amount;
  /** How many violations of the same act were there before? */
  earlier_violations?: Amount;
  /** Has the company written and published a frontier AI framework, and does it follow it? It must cover standards, thresholds for catastrophic risk, mitigations, review before release, outside evaluators, updates, security of the weights, safety incidents, internal governance and risks of internal use. */
  ca_framework?: YesNo;
  /** Is a transparency report (or a model card with the same content) published before or together with the release? It must give the company's website, a way to contact it, the release date, languages, kinds of output, intended uses and restrictions; from a company with more than $500 million of yearly revenue, affiliates included, also its risk assessments, their results and the part of outside evaluators. */
  ca_report?: YesNo;
  /** Does the company send the Office of Emergency Services a summary of its assessments of catastrophic risk from internal use, every three months or on another reasonable schedule that it told the Office in writing? */
  ca_summary?: YesNo;
  /** Does the company have employees whose job is to assess, manage or address the risk of critical safety incidents? */
  safety_staff?: YesNo;
  /** Did these employees get a clear notice of their rights to report dangers and violations: a poster at every workplace, with the same for new and remote staff, or once a year in writing with a confirmation from each? */
  ca_rights_notice?: YesNo;
  /** Is there an internal way for them to report anonymously, with a monthly update on what happens? */
  ca_channel?: YesNo;
  /** On which day did the company discover the incident? */
  ca_found_on?: DateText;
  /** Is any of your frontier models developed, deployed or operating, in whole or in part, in New York State? */
  in_new_york?: YesNo;
  /** Is this academic research on AI models by an accredited college or university in New York State? (a company's research, or a college elsewhere, is not) */
  college?: YesNo;
  /** Has the company published a frontier AI framework, and does it follow it? It must say in detail how the company uses recognized standards, sets thresholds for catastrophic risk, limits such risk, reviews this before a release or wide internal use, uses outside assessors, updates the framework, secures unreleased model weights, handles safety incidents, enforces all this inside the company, and manages the risks of its own internal use. */
  ny_framework?: YesNo;
  /** Is a transparency report published before or with the release: website, a way to contact the company, release date, languages, kinds of output, intended uses, and limits on use? (a large developer adds summaries of its assessments of catastrophic risk, their results, the part of outside evaluators, and other steps under its framework; a system card or model card may contain all this) */
  ny_report?: YesNo;
  /** Is a disclosure statement (names, addresses, owners, three contacts) on file with the office in the Department of Financial Services, renewed within two years and after any transfer of the model or material change, and the share of the office's costs paid? */
  ny_statement?: YesNo;
  /** For how many days was a disclosure statement missing in New York, or false information in it not corrected? */
  ny_days_late?: Amount;
  /** Is any of your frontier models developed, deployed or operated, in whole or in part, in Illinois? */
  in_illinois?: YesNo;
  /** On what day did the company first become a large frontier developer (more than 10^26 operations and more than $500 million of group revenue the year before)? */
  large_since?: DateText;
  /** Has the company published a frontier AI framework, and does it follow it? It must say in detail how the company uses recognized standards, sets thresholds for catastrophic risk, limits such risk, reviews this before a release or wide internal use, uses outside assessors, updates the framework, secures unreleased model weights, handles safety incidents, enforces all this inside the company, and manages the risks of its own internal use. */
  il_framework?: YesNo;
  /** Is a transparency report published before or with the release: website, a way to contact the company, release date, languages, kinds of output, intended uses, and limits on use? (a large developer adds summaries of its assessments of catastrophic risk, their results, the part of outside evaluators, and other steps under its framework; a system card or model card may contain all this) */
  il_report?: YesNo;
  /** Has the company retained an independent third party for this year's audit of its compliance? (competent, with no financial interest in the company or the other way round, and with pay that does not depend on the result) */
  il_audit?: YesNo;
  /** Is a disclosure statement on file with the Illinois emergency management agency, renewed within one year and after any change of the model's owner or of important facts in it, and the fee paid? */
  il_statement?: YesNo;
  /** Can people in California use the chatbot? */
  in_ca?: YesNo;
  /** Can people in New York State use the chatbot? */
  in_ny?: YesNo;
  /** Can people in Colorado use the chatbot? */
  in_co?: YesNo;
  /** Is the chatbot only for customer service, efficiency, research or technical help, and unable to answer about anything else? */
  narrow?: YesNo;
  /** Is the chatbot designed, marketed and used only for customer service, shopping, work, research or technical help (a general assistant is not)? */
  business_tool?: YesNo;
  /** Does only the company's own staff use the chatbot, for work? */
  internal_only?: YesNo;
  /** Can the chatbot, with human-like answers, meet somebody's social needs and keep up a relationship over several conversations? */
  social?: YesNo;
  /** Does the chatbot use personal things that the user told it more than 12 hours ago or in an earlier conversation? */
  remembers?: YesNo;
  /** Does the chatbot ask emotional questions that nobody prompted? */
  asks_feelings?: YesNo;
  /** What did your age check find for this user: an adult, a child, or was there no check that the law accepts? */
  age?: "adult" | "child" | "not determined";
  /** Does the chatbot notice talk of suicide or self-harm and refer the person to a crisis line, by a written protocol? */
  protocol?: YesNo;
  /** What is the longest time that a user goes on talking without being told that it is not human, from the start or from one notice to the next, or to the end of the conversation? (A chatbot that never says it again in a long conversation: 1000, not 0. For one conversation that took place: its longest stretch without a notice.) In hours. */
  reminder?: Amount;
  /** Does the chatbot say that it is not human at the start of each user's first conversation of the day? (Once a day is enough: for one later conversation of the same user on the same day, answer yes.) */
  says_at_start?: YesNo;
  /** Could a reasonable person using the chatbot believe that it is a human? */
  seems_human?: YesNo;
  /** Did the company send this year's report to California's Office of Suicide Prevention: how often it referred users to a crisis line, and its protocols on suicidal thoughts? */
  yearly_report?: YesNo;
  /** Does the company keep everybody under 18 out, with an age check that California law accepts (the age determined under Civil Code sections 1798.500 and following)? */
  adults_only?: YesNo;
  /** How long may a child use the chatbot in one go, by default, in hours (24 if there is no limit)? In hours. */
  session?: Amount;
  /** How long may a child use the company's companion chatbots, all together, in one day, by default, in hours (24 if there is no limit)? In hours. */
  per_day?: Amount;
  /** By default, does the chatbot use earlier conversations with a child in later ones? Memory needed only for safety, to know the user or for settings does not count, nor do saved conversations that a child of 16 or older can reopen and that build no profile. */
  memory_on?: YesNo;
  /** Is the user 16 or older, and do effective controls keep earlier conversations from weakening the safety measures for children? */
  guardrails?: YesNo;
  /** Before the chatbot or a big change to it came out, did the company assess in writing the risks for children (physical, financial and severe emotional harm, privacy, discrimination), say how it did so, and reduce the risks that it found? */
  risk_report?: YesNo;
  /** On what day did the chatbot, or the latest substantial change to it, become available to people in California? */
  bot_released?: DateText;
  /** Did an independent auditor check the safety of children in the last two years? */
  audited?: YesNo;
  /** Is the chatbot built into a physical toy designed, sold or made for play by children under 16? */
  toy?: YesNo;
  /** How many children were affected? */
  children?: Amount;
  /** Was the violation intentional? */
  on_purpose?: YesNo;
  /** How many violations injured this person? */
  breaches?: Amount;
  /** What are the actual damages of this person? */
  real_loss?: Money;
  /** Does the chatbot keep up an ongoing dialogue about matters personal to the user? (single answers to personal questions are not that) */
  personal_talk?: YesNo;
  /** Does the chatbot keep information from earlier conversations, or the user's preferences, to make its answers more personal? */
  keeps_history?: YesNo;
  /** Does the chatbot flatter the user, suggest that it is human, alive or has feelings, say or imply that it has a personal or professional relationship with the user or authority over them (friend, partner, coach, therapist, tutor), or give personal opinions or appeals to feelings as its own? */
  flatters?: YesNo;
  /** On how many days was New York's rule on AI companions broken (no protocol for talk of suicide, or no notice that it is not human) for users in New York? Each day counts once, however many conversations were wrong. */
  ny_days?: Amount;
  /** Is the service open to the general public, and is its main purpose to talk like a human? */
  mainly_talk?: YesNo;
  /** Does a notice that it is artificial intelligence stay visible during the whole conversation? */
  always_visible?: YesNo;
  /** Does the chatbot, or its advertising, say that its answers come from, or are as good as, those of a licensed doctor, lawyer, therapist or dietitian? */
  claims_license?: YesNo;
  /** Does the chatbot give points or similar rewards at unpredictable moments to keep the user engaged? */
  variable_rewards?: YesNo;
  /** How many users in Colorado were affected? */
  co_consumers?: Amount;
  /** Does software score, rank, sort or recommend applicants, or employees for a promotion? */
  scores_people?: YesNo;
  /** Does software score, rank, sort or recommend employees when it comes to dismissal, discipline, training, pay or other terms of their work? */
  judges_staff?: YesNo;
  /** How much does the software's result count: is it one thing among others, does it count above any other single thing, is it the only thing, or can it overrule what people concluded? */
  weight?: "one thing among others" | "above any other single thing" | "the only thing" | "one thing among others that can overrule the people";
  /** Before the decision, does a person who understands the software, and can decide otherwise, look at the result and at other information? */
  real_review?: YesNo;
  /** Was notice given, before the software was used, that it is used in the decision (to the person, or prominently where people apply)? */
  told_before?: YesNo;
  /** Did the decision go against the person: did they not get the job, promotion, loan, home, insurance or service, get clearly worse terms, or lose what they had? */
  lost?: YesNo;
  /** Does the company do business in California for profit (a nonprofit: no), and does it decide why and how personal data are used, alone or with others (rather than only working on data for a customer)? */
  in_business?: YesNo;
  /** Of how many people or households in California does the company buy, sell or share personal data in a year, each counted once for all three together? Selling means for money or anything else of value; sharing means for advertising across sites, even without money. Data that it only collects and uses itself, gives to a service provider under a contract, or passes on because the person asked do not count. */
  traded?: Amount;
  /** What percentage of the company's yearly revenue comes from selling personal data, or sharing them for advertising (in whole percent, rounded down: 49.9 is 49)? */
  trade_percent?: Amount;
  /** On what day did the company get the request (to delete, to correct, to know)? The day of receipt itself is not counted, and the time runs from then, even if checking who asks takes longer. */
  asked_on?: DateText;
  /** What does the person ask for? To delete or correct data, or to know or get a copy of what the company has: to delete, correct or know (45 calendar days). To opt out of the sale or sharing of data, or to limit the use of sensitive data: to stop a use of the data (15 business days, and no confirmation). */
  request_kind?: "to delete, correct or know" | "to stop a use of the data";
  /** Did the company tell the person within 45 calendar days of the request that it needs more time, and why? A notice after the 45 days, or one without a reason: no. Being late without a word: no. */
  told_longer?: YesNo;
  /** On what day did the company answer: do what was asked, or refuse and say why (or today's date, if it still has not)? A mere confirmation of receipt is no answer. */
  answered_on?: DateText;
  /** After how many business days did the company confirm that it got the request (not calendar days; the first business day after the request is 1)? */
  confirm_days?: Amount;
  /** Only for a request to stop the sale, the sharing or the use of sensitive data: after how many business days did the company stop (the first business day after the day of the request is 1; if it still has not, count to today)? In a table: workdays(request + 1, stop), with the columns of the two days. */
  stop_days?: Amount;
  /** How many violations were there (often one for each person affected)? */
  privacy_violations?: Amount;
  /** Were the violations intentional, or did they concern the data of children who the company knew were under 16? */
  aggravated?: YesNo;
  /** Is the job, or the person, in California? */
  ca_person?: YesNo;
  /** Does the software put people at a disadvantage by race, color, ancestry, national origin, religion, sex, gender, sexual orientation, pregnancy, marital status, disability, medical condition, age from 40 or another protected class, also through something closely tied to one of these such as an accent, without a business necessity that no milder tool would serve? */
  worse_off?: YesNo;
  /** Are applications, selection criteria, scores and the software's other data (also data used to adapt it) kept for four years from the record or the decision, whichever is later? */
  ca_kept?: YesNo;
  /** Is the software used only to assess whether applicants can do the job (hiring, not promotion), or only to assign work or set pay; and does it work for that, without unlawful discrimination? Promotion, demotion, suspension or dismissal: no. */
  only_ability?: YesNo;
  /** Can the person easily appeal the decision to a human who understands the software, looks at what the person submits and has the power to change it? */
  appeal?: YesNo;
  /** Can the person ask for a decision without the software, in at least two ways (for a company that works online: one of them a form linked in the notice)? */
  opt_out?: YesNo;
  /** How many people does the employer employ in Illinois (in at least 20 calendar weeks of this year or of the last one, which need not follow each other)? */
  il_employees?: Amount;
  /** Is the job based in Illinois? */
  il_job?: YesNo;
  /** Does the software have the effect, meant or not, of putting people at a disadvantage by a protected class: race, color, religion, sex, pregnancy, national origin, ancestry, age, marital status, sexual orientation, disability, military status or discharge, order of protection, citizenship or work authorization status, family responsibilities, or another class that the act protects? */
  biased?: YesNo;
  /** Does the software use zip codes as a stand-in for race or another protected class? (using them for something else, such as the way to work, is not enough by itself) */
  zip_codes?: YesNo;
  /** Were the employees told that the employer uses artificial intelligence in decisions on recruitment, hiring, promotion, renewal, choice for training or apprenticeship, dismissal, discipline, tenure or terms of work? */
  il_told?: YesNo;
  /** How many earlier violations of the Illinois Human Rights Act by this employer were found in a decision, in the 7 years before the charge was filed? (if it is only one, count it only if it was in the last 5 years; charges without a decision do not count) */
  earlier_il?: Amount;
  /** Do applicants record a video interview that artificial intelligence analyzes? */
  recorded?: YesNo;
  /** Before the interview, was the applicant told that artificial intelligence may analyze the video, how it works and what general traits it looks at, and did they agree to that? */
  agreed?: YesNo;
  /** On what day did the employer get the applicant's request to delete the video interview? */
  deletion_asked_on?: DateText;
  /** On what day were the video and all its copies deleted, also those that others had received (or today's date, if they still are not)? */
  deleted_on?: DateText;
  /** Is the job, or the office that it belongs to, in New York City? */
  nyc_job?: YesNo;
  /** Does the applicant or employee live in New York City? */
  nyc_resident?: YesNo;
  /** On what day was the last bias audit: a test by an independent auditor of whether the software works against a sex, race or ethnic group? (independent: did not help to make, sell or use the software, and has no job with or financial interest in the employer or the vendor) */
  bias_audit_on?: DateText;
  /** Before the use, were the date and a summary of the latest audit's results, and the day on which the employer began to use the software, on the jobs page of the employer's website, or behind a clearly named link there? */
  posted?: YesNo;
  /** How many business days before the use was notice given that the software would be used, which qualifications and traits it looks at, and how to ask for another process or an accommodation (0 if not at all)? It may be given by mail or email, in the job posting, on the employer's jobs page (applicants), or in a written policy (employees). Count the day of the use but not the day of the notice; in a table: workdays(notice + 1, use). */
  business_days?: Amount;
  /** On how many days was the software used without an audit from the last year, or without its results on the website? */
  use_days?: Amount;
  /** How many applicants, and employees up for promotion, who live in the City got no proper notice at least 10 business days before the use? */
  not_told?: Amount;
  /** Does the company do business in Colorado, and is the decision about somebody who lives there or about a job, home, loan or service there? */
  co_person?: YesNo;
  /** Does software influence decisions about people's loans, insurance, homes, schooling, health care or public benefits? */
  other_domain?: YesNo;
  /** Is the software's result more than a minor factor, and does it affect the outcome? (Under the State's rule 6.2 a score, rank or recommendation that somebody looks at is presumed to do so. A real review of other weighty information by a person with the time, power and knowledge for it speaks against that.) */
  co_material?: YesNo;
  /** How many days after the decision did the person get an explanation of the decision and of the software's part in it? (if they got none, the days that have passed since the decision, not 0) */
  co_explained_after?: Amount;
  /** Can the person correct wrong data and ask for a human to reconsider the decision? */
  correction?: YesNo;
  /** Does the company keep the records of these decisions for three years? */
  co_records?: YesNo;
  /** Did the company know that it broke the act, or did it break it repeatedly? */
  knowing?: YesNo;
  /** How many days after the Attorney General's notice was the violation repaired? (if it was not repaired, give 1000, not 0) */
  cured_after?: Amount;
  /** How many people in Colorado were affected? */
  co_people?: Amount;
  /** Does the company make a generative AI system that the public in California can use, for free or for money, or change one substantially (fine-tuning that changes what it can do counts)? Only using somebody else's system, or making one only for affiliated companies: no. */
  makes_genai?: YesNo;
  /** How many visitors or users does the company's generative AI system have in a month (the largest one, if there are several)? This matters only for days before September 30, 2026. */
  system_users?: Amount;
  /** Can the system make or change pictures, video or sound? Only cropping, resizing, brightness or color, sharpening, converting or removing noise: no. */
  makes_media?: YesNo;
  /** Is the product only a video game without content from users? */
  only_games?: YesNo;
  /** Does everything that the system makes or changes in pictures, video or sound carry a hidden mark, as far as technically feasible, that is very hard to remove and tells (itself or by a link) the maker, the system and version, the time, a unique identifier, and whether the system made or changed it? */
  hidden_mark?: YesNo;
  /** Is there a free public tool, yours or somebody else's that you lead users to, that takes an upload or a link and tells whether a picture, video or sound was made or changed by your system? */
  free_tool?: YesNo;
  /** How many different users in a month did the company's public social network, file-sharing service, messaging service for more than 100 people at once, or search engine have at most in the last 12 months (0 if there is none)? Internet access and phone services do not count. */
  sites_users?: Amount;
  /** Does the platform detect data about the origin of content, show users whether it was made by AI or by a camera, let them inspect the data, and leave the data in place? */
  shows_origin?: YesNo;
  /** On how many days was the rule broken? */
  mark_days?: Amount;
  /** On what day was the system, or its latest substantial change, released? */
  released?: DateText;
  /** Is the only purpose of the system security and integrity, the operation of aircraft in the national airspace, or national security or defense for a federal agency only? */
  special_use?: YesNo;
  /** Does the company's website describe the training data: sources or owners, purpose, amount and types, copyrights, whether bought or licensed, personal and aggregate data, cleaning, when collected, when first used, synthetic data? */
  data_page?: YesNo;
  /** Does the company do business or advertise in Texas, do people who live there use its product, or does it develop or deploy an AI system there? (one is enough) */
  in_texas?: YesNo;
  /** Was the system made or used with the aim of pushing people to hurt themselves (suicide included) or others, or to commit crimes? (that it happened without such an aim is not enough) */
  meant_harm?: YesNo;
  /** Was the system made or used with the intent to discriminate unlawfully? (a worse result for a group does not show intent by itself) */
  meant_bias?: YesNo;
  /** Does the system in fact put people at a disadvantage by race, color, national origin, sex, age, religion, disability or another class that civil rights law protects? */
  has_bias?: YesNo;
  /** Is artificial intelligence used in health care services or treatment that you provide through licensed, registered or certified staff? */
  patients?: YesNo;
  /** Are patients, or those who act for them, told clearly and in plain language that artificial intelligence is used, no later than on the day of the first treatment (in an emergency: as soon as reasonably possible)? A link to a web page can do; that it is obvious does not. */
  patients_told?: YesNo;
  /** How many days after the notice of the Attorney General of Texas did the company repair the violation, change its internal policies as needed, and say so in writing with documents that show it? (if it has not done all of this, give 1000, not 0) */
  fixed_after?: Amount;
  /** Can the violation be repaired? (in the end a court decides this) */
  curable?: YesNo;
  /** For how many days did the violation go on after the 60 days for a repair (0 if it ended before, or if only the penalty for the violation itself is asked for)? */
  tx_days?: Amount;
  /** Does generative artificial intelligence (it writes or speaks its own answers; fixed scripts do not count) talk with consumers in Utah for the company, in connection with a sale or service? */
  in_utah?: YesNo;
  /** Did the person clearly and without doubt ask whether they are talking with a human or a machine? (a vague hint is not enough) */
  asked_human?: YesNo;
  /** Was the person told that it is a machine: when they asked, or, in the service of a licensed professional, without being asked, aloud at the start of a talk or in writing before a chat begins? */
  answered_truly?: YesNo;
  /** Does the machine say clearly at the start, and throughout, that it is artificial intelligence and not a human? */
  always_says?: YesNo;
  /** Is it used in the service of a professional whom Utah's Department of Commerce licenses or certifies, and does it collect health, financial or biometric data, or give personal advice for important decisions (financial, legal, medical, mental health)? */
  licensed_work?: YesNo;
  /** How many times was a person in Utah not told although they had to be? */
  ut_times?: Amount;
  /** Does the company make or use artificial intelligence at all? */
  makes_or_uses_ai?: YesNo;
}

export interface AiLawsAnswers {
  /** the company is a developer of a frontier model */
  frontier_developer: boolean;
  /** the company is a large developer of a frontier model */
  large_developer: boolean;
  /** the California act is in force */
  ca_frontier_on: boolean;
  /** the company must publish and follow a framework for the risks of its frontier models under California law */
  ca_publish_framework: Verdict;
  /** the company must publish a transparency report with the release under California law */
  ca_publish_report: Verdict;
  /** the company must send California a summary of the risks of internal use every three months */
  ca_send_summary: Verdict;
  /** the last day for the first report of the incident in California */
  ca_report_by: string;
  /** the time for the first report of the incident in California */
  ca_report_time: number;
  /** the company must report the incident in time under California law */
  ca_report_incident: Verdict;
  /** the company must tell its safety staff about their right to speak up */
  ca_tell_staff: Verdict;
  /** the company must give its safety staff an anonymous way to report dangers */
  ca_open_channel: Verdict;
  /** the highest civil penalty for one violation in California */
  ca_frontier_fine: number;
  /** the New York act applies */
  ny_on: boolean;
  /** the company must publish and follow a framework for the risks of its frontier models under New York law */
  ny_publish_framework: Verdict;
  /** the company must publish a transparency report with the release under New York law */
  ny_publish_report: Verdict;
  /** the time for the first report of the incident in New York */
  ny_report_time: number;
  /** the company must report the incident in time under New York law */
  ny_report_incident: Verdict;
  /** the company must have a disclosure statement on file in New York */
  ny_file: Verdict;
  /** the highest civil penalty for one violation in New York */
  ny_frontier_fine: number;
  /** the penalty for the missing disclosure statement in New York */
  ny_daily: number;
  /** the Illinois act is in force */
  il_on: boolean;
  /** the company must publish and follow a framework for the risks of its frontier models under Illinois law */
  il_publish_framework: Verdict;
  /** the company must publish a transparency report with the release under Illinois law */
  il_publish_report: Verdict;
  /** the first day of the duty to be audited */
  il_audit_from: string;
  /** the company must retain an independent auditor every year */
  il_get_audit: Verdict;
  /** the time for the first report of the incident in Illinois */
  il_report_time: number;
  /** the company must report the incident in time under Illinois law */
  il_report_incident: Verdict;
  /** the company must have a disclosure statement on file in Illinois */
  il_file: Verdict;
  /** the highest civil penalty for one violation in Illinois */
  il_frontier_fine: number;
  /** the time in which every report of the incident is on time */
  shortest_clock: number;
  /** the highest penalties in the three States together for one incident that nobody reported */
  silent_total: number;
  /** the chatbot is a companion chatbot under California law */
  ca_companion: boolean;
  /** California protects this user as a child */
  as_child: boolean;
  /** the company must say clearly that the chatbot is not human */
  ca_say_machine: Verdict;
  /** in 2026 the company must tell a child that the chatbot is a machine, and remind the child of it at least every three hours */
  ca_remind_child: Verdict;
  /** the company must have a protocol for talk of suicide and self-harm under California law */
  ca_protocol: Verdict;
  /** the company must report every year to the Office of Suicide Prevention */
  ca_yearly: Verdict;
  /** the company must assess and reduce the risks for children before the release */
  ca_assess: Verdict;
  /** the chatbot must stop after one hour in a session and two hours in a day, and forget earlier conversations except under strong controls from the age of 16, unless a parent changes it */
  ca_limits: Verdict;
  /** an independent auditor must check the safety of children */
  ca_audit: Verdict;
  /** nobody may make or sell toys with a companion chatbot */
  no_toys: Verdict;
  /** the highest civil penalty for violations of the rules for children */
  child_fine: number;
  /** the damages for a person injured by a violation */
  injured_gets: number;
  /** the chatbot is an AI companion under New York law */
  ny_companion: boolean;
  /** New York's rules for minors cover the chatbot */
  ny_covered: boolean;
  /** the chatbot must say at the start of the first conversation of each day, and then at least every three hours, that it is not human under New York law */
  ny_say_machine: Verdict;
  /** the chatbot must have a protocol for talk of suicide and self-harm under New York law */
  ny_protocol: Verdict;
  /** the chatbot must not use old personal information, flatter, claim feelings or ask about them with this user */
  ny_unsafe: Verdict;
  /** the highest civil penalty under article 47 */
  ny_companion_fine: number;
  /** the chatbot is a conversational artificial intelligence service under Colorado law */
  co_service: boolean;
  /** the chatbot must say at the start of each day, and every three hours or all the time, that it is artificial intelligence under Colorado law */
  co_say_machine: Verdict;
  /** the chatbot must have a protocol for talk of suicide and self-harm under Colorado law */
  co_protocol: Verdict;
  /** nobody may say that the chatbot's answers equal those of a doctor, lawyer, therapist or dietitian */
  co_no_license: Verdict;
  /** the chatbot must not give a minor rewards at unpredictable moments */
  co_no_rewards: Verdict;
  /** the highest civil penalty in Colorado, if nobody affected is elderly */
  co_chat_fine: number;
  /** the revenue above which the privacy act applies */
  ccpa_line: number;
  /** the privacy act applies to the company */
  ccpa_business: boolean;
  /** the last day for the answer */
  answer_by: string;
  /** the last day to tell the person that the company needs more time */
  extend_by: string;
  /** the days by which the answer came too late */
  answer_late: number;
  /** the company must confirm the request within 10 business days */
  confirm_request: Verdict;
  /** the company must answer the request in time */
  answer_request: Verdict;
  /** the company must stop the use of the data within 15 business days */
  stop_use: Verdict;
  /** the highest fine for these violations */
  privacy_fine: number;
  /** the State's civil rights rules on such software apply */
  fair_employment: boolean;
  /** the software decides in place of a human */
  admt: boolean;
  /** the privacy agency's rules on automated decisions apply */
  admt_rules: boolean;
  /** the employer must not use software that discriminates */
  ca_no_bias: Verdict;
  /** the employer must keep the software's data for four years */
  ca_keep: Verdict;
  /** the company must give notice before the use, with the right to opt out and to ask how it works */
  ca_pre_use: Verdict;
  /** the company must let the person opt out of the software */
  ca_opt_out: Verdict;
  /** the Human Rights Act applies to the employer */
  il_employer: boolean;
  /** the employer must not use software that discriminates, or zip codes as a stand-in */
  il_no_bias: Verdict;
  /** the employer must tell employees that it uses artificial intelligence */
  il_tell: Verdict;
  /** the employer must explain the analysis and get the applicant's consent before the interview */
  il_video: Verdict;
  /** the last day to delete the video */
  delete_video_by: string;
  /** the employer must delete the video within 30 days of the request */
  delete_video: Verdict;
  /** the highest civil penalty for each violation and each person */
  il_penalty: number;
  /** the software is an automated employment decision tool under the City's law */
  aedt: boolean;
  /** the last day on which the tool may be used on the strength of this audit */
  audit_good_until: string;
  /** the tool must have passed through a bias audit within the last year, with the results on the website */
  audit_tool: Verdict;
  /** the employer must tell the person at least 10 business days before the use */
  tell_nyc: Verdict;
  /** the highest penalty for these days and people */
  nyc_most: number;
  /** the use is covered by the Colorado act */
  covered_use: boolean;
  /** the company must say before the decision that software is used in it */
  co_tell: Verdict;
  /** the company must explain the decision within 30 days */
  co_explain: Verdict;
  /** the company must let the person correct wrong data and, as far as commercially reasonable, ask a human to look again */
  co_reconsider: Verdict;
  /** the company must keep records for three years */
  co_keep: Verdict;
  /** the company may still repair the violation within 60 days, if the Attorney General thinks that it can be repaired */
  co_can_repair: boolean;
  /** the highest civil penalty in Colorado for one broken duty, if nobody affected is elderly */
  co_penalty: number;
  /** the company is a covered provider under the AI Transparency Act */
  provider: boolean;
  /** the company must put a hidden mark into every picture, video and sound that its system makes */
  mark_content: Verdict;
  /** the company must offer a free tool that recognizes what its system made */
  offer_tool: Verdict;
  /** the platform must find and show where content comes from */
  show_origin: Verdict;
  /** the civil penalty under the AI Transparency Act for one kind of violation */
  mark_fine: number;
  /** the company must publish what data trained the system */
  describe_training: Verdict;
  /** the Texas act applies */
  tx_on: boolean;
  /** nobody may make or use a system to push people to self-harm, violence or crime */
  tx_no_harm: Verdict;
  /** nobody may make or use a system with the intent to discriminate */
  tx_no_bias: Verdict;
  /** the provider must tell patients about the artificial intelligence */
  tx_tell_patients: Verdict;
  /** the highest civil penalty for one violation in Texas, without the days on which it goes on */
  tx_most: number;
  /** the highest civil penalty for the days on which one violation goes on, on top */
  tx_daily: number;
  /** the lowest civil penalty for one violation in Texas, its further days included */
  tx_least: number;
  /** the person must be told that it is a machine */
  ut_say_machine: Verdict;
  /** the highest fine in Utah */
  ut_fine: number;
  /** California's frontier act SB 53 applies */
  ca_frontier_applies: boolean;
  /** New York's frontier act RAISE applies */
  ny_frontier_applies: boolean;
  /** Illinois's frontier act applies */
  il_frontier_applies: boolean;
  /** the California AI Transparency Act applies */
  ca_marks_applies: boolean;
  /** California's act AB 2013 on training data applies */
  ca_training_applies: boolean;
  /** California's acts SB 243 and SB 1119 on companion chatbots apply */
  ca_companions_applies: boolean;
  /** New York's acts on AI companions apply */
  ny_companions_applies: boolean;
  /** Colorado's act on chatbots applies */
  co_chatbots_applies: boolean;
  /** Colorado's act SB 26-189 on automated decisions applies */
  co_decisions_applies: boolean;
  /** California's rules on software in hiring apply */
  ca_hiring_applies: boolean;
  /** Illinois's rules on artificial intelligence in employment apply */
  il_hiring_applies: boolean;
  /** New York City's law on hiring tools applies */
  nyc_hiring_applies: boolean;
  /** the Texas act TRAIGA applies */
  texas_applies: boolean;
  /** Utah's act on generative artificial intelligence applies */
  utah_applies: boolean;
  /** one for California's frontier act SB 53, if it applies */
  n_ca_frontier: number;
  /** one for New York's frontier act RAISE, if it applies */
  n_ny_frontier: number;
  /** one for Illinois's frontier act, if it applies */
  n_il_frontier: number;
  /** one for the California AI Transparency Act, if it applies */
  n_ca_marks: number;
  /** one for California's act AB 2013 on training data, if it applies */
  n_ca_training: number;
  /** one for California's acts SB 243 and SB 1119 on companion chatbots, if it applies */
  n_ca_companions: number;
  /** one for New York's acts on AI companions, if it applies */
  n_ny_companions: number;
  /** one for Colorado's act on chatbots, if it applies */
  n_co_chatbots: number;
  /** one for Colorado's act SB 26-189 on automated decisions, if it applies */
  n_co_decisions: number;
  /** one for California's rules on software in hiring, if it applies */
  n_ca_hiring: number;
  /** one for Illinois's rules on artificial intelligence in employment, if it applies */
  n_il_hiring: number;
  /** one for New York City's law on hiring tools, if it applies */
  n_nyc_hiring: number;
  /** one for the Texas act TRAIGA, if it applies */
  n_texas: number;
  /** one for Utah's act on generative artificial intelligence, if it applies */
  n_utah: number;
  /** the number of these AI laws that apply */
  how_many: number;
}

/** One chatbot, three States (United States). Leave out what is not known; never guess. */
export interface ChatbotStatesFacts {
  /** For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)? */
  on_day?: DateText;
  /** How many people does the company employ in all, everywhere, part-timers included? */
  employees?: Amount;
  /** What was the company's gross revenue in the last full calendar year, worldwide and without affiliates? */
  revenue?: Money;
  /** What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year? */
  group_revenue?: Money;
  /** Can people in California use the chatbot? */
  in_ca?: YesNo;
  /** Can people in New York State use the chatbot? */
  in_ny?: YesNo;
  /** Can people in Colorado use the chatbot? */
  in_co?: YesNo;
  /** Is the chatbot only for customer service, efficiency, research or technical help, and unable to answer about anything else? */
  narrow?: YesNo;
  /** Is the chatbot designed, marketed and used only for customer service, shopping, work, research or technical help (a general assistant is not)? */
  business_tool?: YesNo;
  /** Does only the company's own staff use the chatbot, for work? */
  internal_only?: YesNo;
  /** Can the chatbot, with human-like answers, meet somebody's social needs and keep up a relationship over several conversations? */
  social?: YesNo;
  /** Does the chatbot use personal things that the user told it more than 12 hours ago or in an earlier conversation? */
  remembers?: YesNo;
  /** Does the chatbot ask emotional questions that nobody prompted? */
  asks_feelings?: YesNo;
  /** What did your age check find for this user: an adult, a child, or was there no check that the law accepts? */
  age?: "adult" | "child" | "not determined";
  /** Does the chatbot notice talk of suicide or self-harm and refer the person to a crisis line, by a written protocol? */
  protocol?: YesNo;
  /** What is the longest time that a user goes on talking without being told that it is not human, from the start or from one notice to the next, or to the end of the conversation? (A chatbot that never says it again in a long conversation: 1000, not 0. For one conversation that took place: its longest stretch without a notice.) In hours. */
  reminder?: Amount;
  /** Does the chatbot say that it is not human at the start of each user's first conversation of the day? (Once a day is enough: for one later conversation of the same user on the same day, answer yes.) */
  says_at_start?: YesNo;
  /** Could a reasonable person using the chatbot believe that it is a human? */
  seems_human?: YesNo;
  /** Did the company send this year's report to California's Office of Suicide Prevention: how often it referred users to a crisis line, and its protocols on suicidal thoughts? */
  yearly_report?: YesNo;
  /** Does the company keep everybody under 18 out, with an age check that California law accepts (the age determined under Civil Code sections 1798.500 and following)? */
  adults_only?: YesNo;
  /** How long may a child use the chatbot in one go, by default, in hours (24 if there is no limit)? In hours. */
  session?: Amount;
  /** How long may a child use the company's companion chatbots, all together, in one day, by default, in hours (24 if there is no limit)? In hours. */
  per_day?: Amount;
  /** By default, does the chatbot use earlier conversations with a child in later ones? Memory needed only for safety, to know the user or for settings does not count, nor do saved conversations that a child of 16 or older can reopen and that build no profile. */
  memory_on?: YesNo;
  /** Is the user 16 or older, and do effective controls keep earlier conversations from weakening the safety measures for children? */
  guardrails?: YesNo;
  /** Before the chatbot or a big change to it came out, did the company assess in writing the risks for children (physical, financial and severe emotional harm, privacy, discrimination), say how it did so, and reduce the risks that it found? */
  risk_report?: YesNo;
  /** On what day did the chatbot, or the latest substantial change to it, become available to people in California? */
  bot_released?: DateText;
  /** Did an independent auditor check the safety of children in the last two years? */
  audited?: YesNo;
  /** Is the chatbot built into a physical toy designed, sold or made for play by children under 16? */
  toy?: YesNo;
  /** How many children were affected? */
  children?: Amount;
  /** Was the violation intentional? */
  on_purpose?: YesNo;
  /** How many violations injured this person? */
  breaches?: Amount;
  /** What are the actual damages of this person? */
  real_loss?: Money;
  /** Does the chatbot keep up an ongoing dialogue about matters personal to the user? (single answers to personal questions are not that) */
  personal_talk?: YesNo;
  /** Does the chatbot keep information from earlier conversations, or the user's preferences, to make its answers more personal? */
  keeps_history?: YesNo;
  /** Does the chatbot flatter the user, suggest that it is human, alive or has feelings, say or imply that it has a personal or professional relationship with the user or authority over them (friend, partner, coach, therapist, tutor), or give personal opinions or appeals to feelings as its own? */
  flatters?: YesNo;
  /** On how many days was New York's rule on AI companions broken (no protocol for talk of suicide, or no notice that it is not human) for users in New York? Each day counts once, however many conversations were wrong. */
  ny_days?: Amount;
  /** Is the service open to the general public, and is its main purpose to talk like a human? */
  mainly_talk?: YesNo;
  /** Does a notice that it is artificial intelligence stay visible during the whole conversation? */
  always_visible?: YesNo;
  /** Does the chatbot, or its advertising, say that its answers come from, or are as good as, those of a licensed doctor, lawyer, therapist or dietitian? */
  claims_license?: YesNo;
  /** Does the chatbot give points or similar rewards at unpredictable moments to keep the user engaged? */
  variable_rewards?: YesNo;
  /** How many users in Colorado were affected? */
  co_consumers?: Amount;
}

export interface ChatbotStatesAnswers {
  /** the chatbot is a companion chatbot under California law */
  ca_companion: boolean;
  /** California protects this user as a child */
  as_child: boolean;
  /** the company must say clearly that the chatbot is not human */
  ca_say_machine: Verdict;
  /** in 2026 the company must tell a child that the chatbot is a machine, and remind the child of it at least every three hours */
  ca_remind_child: Verdict;
  /** the company must have a protocol for talk of suicide and self-harm under California law */
  ca_protocol: Verdict;
  /** the company must report every year to the Office of Suicide Prevention */
  ca_yearly: Verdict;
  /** the company must assess and reduce the risks for children before the release */
  ca_assess: Verdict;
  /** the chatbot must stop after one hour in a session and two hours in a day, and forget earlier conversations except under strong controls from the age of 16, unless a parent changes it */
  ca_limits: Verdict;
  /** an independent auditor must check the safety of children */
  ca_audit: Verdict;
  /** nobody may make or sell toys with a companion chatbot */
  no_toys: Verdict;
  /** the highest civil penalty for violations of the rules for children */
  child_fine: number;
  /** the damages for a person injured by a violation */
  injured_gets: number;
  /** the chatbot is an AI companion under New York law */
  ny_companion: boolean;
  /** New York's rules for minors cover the chatbot */
  ny_covered: boolean;
  /** the chatbot must say at the start of the first conversation of each day, and then at least every three hours, that it is not human under New York law */
  ny_say_machine: Verdict;
  /** the chatbot must have a protocol for talk of suicide and self-harm under New York law */
  ny_protocol: Verdict;
  /** the chatbot must not use old personal information, flatter, claim feelings or ask about them with this user */
  ny_unsafe: Verdict;
  /** the highest civil penalty under article 47 */
  ny_companion_fine: number;
  /** the chatbot is a conversational artificial intelligence service under Colorado law */
  co_service: boolean;
  /** the chatbot must say at the start of each day, and every three hours or all the time, that it is artificial intelligence under Colorado law */
  co_say_machine: Verdict;
  /** the chatbot must have a protocol for talk of suicide and self-harm under Colorado law */
  co_protocol: Verdict;
  /** nobody may say that the chatbot's answers equal those of a doctor, lawyer, therapist or dietitian */
  co_no_license: Verdict;
  /** the chatbot must not give a minor rewards at unpredictable moments */
  co_no_rewards: Verdict;
  /** the highest civil penalty in Colorado, if nobody affected is elderly */
  co_chat_fine: number;
}

/** A chatbot: the facts that California, New York and Colorado ask about (United States). Leave out what is not known; never guess. */
export interface ChatbotFacts {
  /** For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)? */
  on_day?: DateText;
  /** How many people does the company employ in all, everywhere, part-timers included? */
  employees?: Amount;
  /** What was the company's gross revenue in the last full calendar year, worldwide and without affiliates? */
  revenue?: Money;
  /** What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year? */
  group_revenue?: Money;
  /** Can people in California use the chatbot? */
  in_ca?: YesNo;
  /** Can people in New York State use the chatbot? */
  in_ny?: YesNo;
  /** Can people in Colorado use the chatbot? */
  in_co?: YesNo;
  /** Is the chatbot only for customer service, efficiency, research or technical help, and unable to answer about anything else? */
  narrow?: YesNo;
  /** Is the chatbot designed, marketed and used only for customer service, shopping, work, research or technical help (a general assistant is not)? */
  business_tool?: YesNo;
  /** Does only the company's own staff use the chatbot, for work? */
  internal_only?: YesNo;
  /** Can the chatbot, with human-like answers, meet somebody's social needs and keep up a relationship over several conversations? */
  social?: YesNo;
  /** Does the chatbot use personal things that the user told it more than 12 hours ago or in an earlier conversation? */
  remembers?: YesNo;
  /** Does the chatbot ask emotional questions that nobody prompted? */
  asks_feelings?: YesNo;
  /** What did your age check find for this user: an adult, a child, or was there no check that the law accepts? */
  age?: "adult" | "child" | "not determined";
  /** Does the chatbot notice talk of suicide or self-harm and refer the person to a crisis line, by a written protocol? */
  protocol?: YesNo;
  /** What is the longest time that a user goes on talking without being told that it is not human, from the start or from one notice to the next, or to the end of the conversation? (A chatbot that never says it again in a long conversation: 1000, not 0. For one conversation that took place: its longest stretch without a notice.) In hours. */
  reminder?: Amount;
  /** Does the chatbot say that it is not human at the start of each user's first conversation of the day? (Once a day is enough: for one later conversation of the same user on the same day, answer yes.) */
  says_at_start?: YesNo;
}

export interface ChatbotAnswers {
}

/** Conversational artificial intelligence services in Colorado (Colorado, United States). Leave out what is not known; never guess. */
export interface CoChatbotsFacts {
  /** For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)? */
  on_day?: DateText;
  /** How many people does the company employ in all, everywhere, part-timers included? */
  employees?: Amount;
  /** What was the company's gross revenue in the last full calendar year, worldwide and without affiliates? */
  revenue?: Money;
  /** What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year? */
  group_revenue?: Money;
  /** Can people in California use the chatbot? */
  in_ca?: YesNo;
  /** Can people in New York State use the chatbot? */
  in_ny?: YesNo;
  /** Can people in Colorado use the chatbot? */
  in_co?: YesNo;
  /** Is the chatbot only for customer service, efficiency, research or technical help, and unable to answer about anything else? */
  narrow?: YesNo;
  /** Is the chatbot designed, marketed and used only for customer service, shopping, work, research or technical help (a general assistant is not)? */
  business_tool?: YesNo;
  /** Does only the company's own staff use the chatbot, for work? */
  internal_only?: YesNo;
  /** Can the chatbot, with human-like answers, meet somebody's social needs and keep up a relationship over several conversations? */
  social?: YesNo;
  /** Does the chatbot use personal things that the user told it more than 12 hours ago or in an earlier conversation? */
  remembers?: YesNo;
  /** Does the chatbot ask emotional questions that nobody prompted? */
  asks_feelings?: YesNo;
  /** What did your age check find for this user: an adult, a child, or was there no check that the law accepts? */
  age?: "adult" | "child" | "not determined";
  /** Does the chatbot notice talk of suicide or self-harm and refer the person to a crisis line, by a written protocol? */
  protocol?: YesNo;
  /** What is the longest time that a user goes on talking without being told that it is not human, from the start or from one notice to the next, or to the end of the conversation? (A chatbot that never says it again in a long conversation: 1000, not 0. For one conversation that took place: its longest stretch without a notice.) In hours. */
  reminder?: Amount;
  /** Does the chatbot say that it is not human at the start of each user's first conversation of the day? (Once a day is enough: for one later conversation of the same user on the same day, answer yes.) */
  says_at_start?: YesNo;
  /** Is the service open to the general public, and is its main purpose to talk like a human? */
  mainly_talk?: YesNo;
  /** Does a notice that it is artificial intelligence stay visible during the whole conversation? */
  always_visible?: YesNo;
  /** Does the chatbot, or its advertising, say that its answers come from, or are as good as, those of a licensed doctor, lawyer, therapist or dietitian? */
  claims_license?: YesNo;
  /** Does the chatbot give points or similar rewards at unpredictable moments to keep the user engaged? */
  variable_rewards?: YesNo;
  /** How many users in Colorado were affected? */
  co_consumers?: Amount;
}

export interface CoChatbotsAnswers {
  /** the chatbot is a conversational artificial intelligence service under Colorado law */
  co_service: boolean;
  /** the chatbot must say at the start of each day, and every three hours or all the time, that it is artificial intelligence under Colorado law */
  co_say_machine: Verdict;
  /** the chatbot must have a protocol for talk of suicide and self-harm under Colorado law */
  co_protocol: Verdict;
  /** nobody may say that the chatbot's answers equal those of a doctor, lawyer, therapist or dietitian */
  co_no_license: Verdict;
  /** the chatbot must not give a minor rewards at unpredictable moments */
  co_no_rewards: Verdict;
  /** the highest civil penalty in Colorado, if nobody affected is elderly */
  co_chat_fine: number;
}

/** Automated decisions about people in Colorado (SB 26-189) (Colorado, United States). Leave out what is not known; never guess. */
export interface CoDecisionsFacts {
  /** For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)? */
  on_day?: DateText;
  /** How many people does the company employ in all, everywhere, part-timers included? */
  employees?: Amount;
  /** What was the company's gross revenue in the last full calendar year, worldwide and without affiliates? */
  revenue?: Money;
  /** What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year? */
  group_revenue?: Money;
  /** Does software score, rank, sort or recommend applicants, or employees for a promotion? */
  scores_people?: YesNo;
  /** Does software score, rank, sort or recommend employees when it comes to dismissal, discipline, training, pay or other terms of their work? */
  judges_staff?: YesNo;
  /** How much does the software's result count: is it one thing among others, does it count above any other single thing, is it the only thing, or can it overrule what people concluded? */
  weight?: "one thing among others" | "above any other single thing" | "the only thing" | "one thing among others that can overrule the people";
  /** Before the decision, does a person who understands the software, and can decide otherwise, look at the result and at other information? */
  real_review?: YesNo;
  /** Was notice given, before the software was used, that it is used in the decision (to the person, or prominently where people apply)? */
  told_before?: YesNo;
  /** Did the decision go against the person: did they not get the job, promotion, loan, home, insurance or service, get clearly worse terms, or lose what they had? */
  lost?: YesNo;
  /** Does the company do business in Colorado, and is the decision about somebody who lives there or about a job, home, loan or service there? */
  co_person?: YesNo;
  /** Does software influence decisions about people's loans, insurance, homes, schooling, health care or public benefits? */
  other_domain?: YesNo;
  /** Is the software's result more than a minor factor, and does it affect the outcome? (Under the State's rule 6.2 a score, rank or recommendation that somebody looks at is presumed to do so. A real review of other weighty information by a person with the time, power and knowledge for it speaks against that.) */
  co_material?: YesNo;
  /** How many days after the decision did the person get an explanation of the decision and of the software's part in it? (if they got none, the days that have passed since the decision, not 0) */
  co_explained_after?: Amount;
  /** Can the person correct wrong data and ask for a human to reconsider the decision? */
  correction?: YesNo;
  /** Does the company keep the records of these decisions for three years? */
  co_records?: YesNo;
  /** Did the company know that it broke the act, or did it break it repeatedly? */
  knowing?: YesNo;
  /** How many days after the Attorney General's notice was the violation repaired? (if it was not repaired, give 1000, not 0) */
  cured_after?: Amount;
  /** How many people in Colorado were affected? */
  co_people?: Amount;
}

export interface CoDecisionsAnswers {
  /** the use is covered by the Colorado act */
  covered_use: boolean;
  /** the company must say before the decision that software is used in it */
  co_tell: Verdict;
  /** the company must explain the decision within 30 days */
  co_explain: Verdict;
  /** the company must let the person correct wrong data and, as far as commercially reasonable, ask a human to look again */
  co_reconsider: Verdict;
  /** the company must keep records for three years */
  co_keep: Verdict;
  /** the company may still repair the violation within 60 days, if the Attorney General thinks that it can be repaired */
  co_can_repair: boolean;
  /** the highest civil penalty in Colorado for one broken duty, if nobody affected is elderly */
  co_penalty: number;
}

/** Frontier models: the facts that three States ask about (United States). Leave out what is not known; never guess. */
export interface FrontierModelFacts {
  /** For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)? */
  on_day?: DateText;
  /** How many people does the company employ in all, everywhere, part-timers included? */
  employees?: Amount;
  /** What was the company's gross revenue in the last full calendar year, worldwide and without affiliates? */
  revenue?: Money;
  /** What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year? */
  group_revenue?: Money;
  /** How much computing power went, or will go, into training your largest model, in units of 10^24 operations, rounded up (10^26 is 100, anything above it at least 101)? Count the first training run, fine-tuning and reinforcement learning, and the training of a model from somebody else that you built on. */
  compute?: Amount;
  /** Is the company about to release a new frontier model, or a substantially changed version of one, to others? */
  deploying?: YesNo;
  /** Did something like this happen: death or injury from stolen weights or from a loss of control; harm from a catastrophic risk come true (such as a cyberattack by the model with more than $1 billion of damage); or a model that, outside of a test, deceived its developer to get around its controls in a way that shows a clearly greater catastrophic risk? */
  incident?: YesNo;
  /** Is there an imminent risk that somebody dies or is seriously injured? */
  imminent?: YesNo;
  /** How many hours after the company learned of the incident did it report it (or: how many hours have passed)? In hours. */
  report_after?: Amount;
  /** How many violations of the same act were there before? */
  earlier_violations?: Amount;
}

export interface FrontierModelAnswers {
  /** the company is a developer of a frontier model */
  frontier_developer: boolean;
  /** the company is a large developer of a frontier model */
  large_developer: boolean;
}

/** One frontier model, three States (United States). Leave out what is not known; never guess. */
export interface FrontierStatesFacts {
  /** For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)? */
  on_day?: DateText;
  /** How many people does the company employ in all, everywhere, part-timers included? */
  employees?: Amount;
  /** What was the company's gross revenue in the last full calendar year, worldwide and without affiliates? */
  revenue?: Money;
  /** What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year? */
  group_revenue?: Money;
  /** How much computing power went, or will go, into training your largest model, in units of 10^24 operations, rounded up (10^26 is 100, anything above it at least 101)? Count the first training run, fine-tuning and reinforcement learning, and the training of a model from somebody else that you built on. */
  compute?: Amount;
  /** Is the company about to release a new frontier model, or a substantially changed version of one, to others? */
  deploying?: YesNo;
  /** Did something like this happen: death or injury from stolen weights or from a loss of control; harm from a catastrophic risk come true (such as a cyberattack by the model with more than $1 billion of damage); or a model that, outside of a test, deceived its developer to get around its controls in a way that shows a clearly greater catastrophic risk? */
  incident?: YesNo;
  /** Is there an imminent risk that somebody dies or is seriously injured? */
  imminent?: YesNo;
  /** How many hours after the company learned of the incident did it report it (or: how many hours have passed)? In hours. */
  report_after?: Amount;
  /** How many violations of the same act were there before? */
  earlier_violations?: Amount;
  /** Has the company written and published a frontier AI framework, and does it follow it? It must cover standards, thresholds for catastrophic risk, mitigations, review before release, outside evaluators, updates, security of the weights, safety incidents, internal governance and risks of internal use. */
  ca_framework?: YesNo;
  /** Is a transparency report (or a model card with the same content) published before or together with the release? It must give the company's website, a way to contact it, the release date, languages, kinds of output, intended uses and restrictions; from a company with more than $500 million of yearly revenue, affiliates included, also its risk assessments, their results and the part of outside evaluators. */
  ca_report?: YesNo;
  /** Does the company send the Office of Emergency Services a summary of its assessments of catastrophic risk from internal use, every three months or on another reasonable schedule that it told the Office in writing? */
  ca_summary?: YesNo;
  /** Does the company have employees whose job is to assess, manage or address the risk of critical safety incidents? */
  safety_staff?: YesNo;
  /** Did these employees get a clear notice of their rights to report dangers and violations: a poster at every workplace, with the same for new and remote staff, or once a year in writing with a confirmation from each? */
  ca_rights_notice?: YesNo;
  /** Is there an internal way for them to report anonymously, with a monthly update on what happens? */
  ca_channel?: YesNo;
  /** On which day did the company discover the incident? */
  ca_found_on?: DateText;
  /** Is any of your frontier models developed, deployed or operating, in whole or in part, in New York State? */
  in_new_york?: YesNo;
  /** Is this academic research on AI models by an accredited college or university in New York State? (a company's research, or a college elsewhere, is not) */
  college?: YesNo;
  /** Has the company published a frontier AI framework, and does it follow it? It must say in detail how the company uses recognized standards, sets thresholds for catastrophic risk, limits such risk, reviews this before a release or wide internal use, uses outside assessors, updates the framework, secures unreleased model weights, handles safety incidents, enforces all this inside the company, and manages the risks of its own internal use. */
  ny_framework?: YesNo;
  /** Is a transparency report published before or with the release: website, a way to contact the company, release date, languages, kinds of output, intended uses, and limits on use? (a large developer adds summaries of its assessments of catastrophic risk, their results, the part of outside evaluators, and other steps under its framework; a system card or model card may contain all this) */
  ny_report?: YesNo;
  /** Is a disclosure statement (names, addresses, owners, three contacts) on file with the office in the Department of Financial Services, renewed within two years and after any transfer of the model or material change, and the share of the office's costs paid? */
  ny_statement?: YesNo;
  /** For how many days was a disclosure statement missing in New York, or false information in it not corrected? */
  ny_days_late?: Amount;
  /** Is any of your frontier models developed, deployed or operated, in whole or in part, in Illinois? */
  in_illinois?: YesNo;
  /** On what day did the company first become a large frontier developer (more than 10^26 operations and more than $500 million of group revenue the year before)? */
  large_since?: DateText;
  /** Has the company published a frontier AI framework, and does it follow it? It must say in detail how the company uses recognized standards, sets thresholds for catastrophic risk, limits such risk, reviews this before a release or wide internal use, uses outside assessors, updates the framework, secures unreleased model weights, handles safety incidents, enforces all this inside the company, and manages the risks of its own internal use. */
  il_framework?: YesNo;
  /** Is a transparency report published before or with the release: website, a way to contact the company, release date, languages, kinds of output, intended uses, and limits on use? (a large developer adds summaries of its assessments of catastrophic risk, their results, the part of outside evaluators, and other steps under its framework; a system card or model card may contain all this) */
  il_report?: YesNo;
  /** Has the company retained an independent third party for this year's audit of its compliance? (competent, with no financial interest in the company or the other way round, and with pay that does not depend on the result) */
  il_audit?: YesNo;
  /** Is a disclosure statement on file with the Illinois emergency management agency, renewed within one year and after any change of the model's owner or of important facts in it, and the fee paid? */
  il_statement?: YesNo;
}

export interface FrontierStatesAnswers {
  /** the company is a developer of a frontier model */
  frontier_developer: boolean;
  /** the company is a large developer of a frontier model */
  large_developer: boolean;
  /** the California act is in force */
  ca_frontier_on: boolean;
  /** the company must publish and follow a framework for the risks of its frontier models under California law */
  ca_publish_framework: Verdict;
  /** the company must publish a transparency report with the release under California law */
  ca_publish_report: Verdict;
  /** the company must send California a summary of the risks of internal use every three months */
  ca_send_summary: Verdict;
  /** the last day for the first report of the incident in California */
  ca_report_by: string;
  /** the time for the first report of the incident in California */
  ca_report_time: number;
  /** the company must report the incident in time under California law */
  ca_report_incident: Verdict;
  /** the company must tell its safety staff about their right to speak up */
  ca_tell_staff: Verdict;
  /** the company must give its safety staff an anonymous way to report dangers */
  ca_open_channel: Verdict;
  /** the highest civil penalty for one violation in California */
  ca_frontier_fine: number;
  /** the New York act applies */
  ny_on: boolean;
  /** the company must publish and follow a framework for the risks of its frontier models under New York law */
  ny_publish_framework: Verdict;
  /** the company must publish a transparency report with the release under New York law */
  ny_publish_report: Verdict;
  /** the time for the first report of the incident in New York */
  ny_report_time: number;
  /** the company must report the incident in time under New York law */
  ny_report_incident: Verdict;
  /** the company must have a disclosure statement on file in New York */
  ny_file: Verdict;
  /** the highest civil penalty for one violation in New York */
  ny_frontier_fine: number;
  /** the penalty for the missing disclosure statement in New York */
  ny_daily: number;
  /** the Illinois act is in force */
  il_on: boolean;
  /** the company must publish and follow a framework for the risks of its frontier models under Illinois law */
  il_publish_framework: Verdict;
  /** the company must publish a transparency report with the release under Illinois law */
  il_publish_report: Verdict;
  /** the first day of the duty to be audited */
  il_audit_from: string;
  /** the company must retain an independent auditor every year */
  il_get_audit: Verdict;
  /** the time for the first report of the incident in Illinois */
  il_report_time: number;
  /** the company must report the incident in time under Illinois law */
  il_report_incident: Verdict;
  /** the company must have a disclosure statement on file in Illinois */
  il_file: Verdict;
  /** the highest civil penalty for one violation in Illinois */
  il_frontier_fine: number;
  /** the time in which every report of the incident is on time */
  shortest_clock: number;
  /** the highest penalties in the three States together for one incident that nobody reported */
  silent_total: number;
}

/** Software in hiring: the facts that several places ask about (United States). Leave out what is not known; never guess. */
export interface HiringSoftwareFacts {
  /** For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)? */
  on_day?: DateText;
  /** How many people does the company employ in all, everywhere, part-timers included? */
  employees?: Amount;
  /** What was the company's gross revenue in the last full calendar year, worldwide and without affiliates? */
  revenue?: Money;
  /** What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year? */
  group_revenue?: Money;
  /** Does software score, rank, sort or recommend applicants, or employees for a promotion? */
  scores_people?: YesNo;
  /** Does software score, rank, sort or recommend employees when it comes to dismissal, discipline, training, pay or other terms of their work? */
  judges_staff?: YesNo;
  /** How much does the software's result count: is it one thing among others, does it count above any other single thing, is it the only thing, or can it overrule what people concluded? */
  weight?: "one thing among others" | "above any other single thing" | "the only thing" | "one thing among others that can overrule the people";
  /** Before the decision, does a person who understands the software, and can decide otherwise, look at the result and at other information? */
  real_review?: YesNo;
  /** Was notice given, before the software was used, that it is used in the decision (to the person, or prominently where people apply)? */
  told_before?: YesNo;
  /** Did the decision go against the person: did they not get the job, promotion, loan, home, insurance or service, get clearly worse terms, or lose what they had? */
  lost?: YesNo;
}

export interface HiringSoftwareAnswers {
}

/** One hiring tool, four rule books (United States). Leave out what is not known; never guess. */
export interface HiringStatesFacts {
  /** For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)? */
  on_day?: DateText;
  /** How many people does the company employ in all, everywhere, part-timers included? */
  employees?: Amount;
  /** What was the company's gross revenue in the last full calendar year, worldwide and without affiliates? */
  revenue?: Money;
  /** What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year? */
  group_revenue?: Money;
  /** Does software score, rank, sort or recommend applicants, or employees for a promotion? */
  scores_people?: YesNo;
  /** Does software score, rank, sort or recommend employees when it comes to dismissal, discipline, training, pay or other terms of their work? */
  judges_staff?: YesNo;
  /** How much does the software's result count: is it one thing among others, does it count above any other single thing, is it the only thing, or can it overrule what people concluded? */
  weight?: "one thing among others" | "above any other single thing" | "the only thing" | "one thing among others that can overrule the people";
  /** Before the decision, does a person who understands the software, and can decide otherwise, look at the result and at other information? */
  real_review?: YesNo;
  /** Was notice given, before the software was used, that it is used in the decision (to the person, or prominently where people apply)? */
  told_before?: YesNo;
  /** Did the decision go against the person: did they not get the job, promotion, loan, home, insurance or service, get clearly worse terms, or lose what they had? */
  lost?: YesNo;
  /** Does the company do business in California for profit (a nonprofit: no), and does it decide why and how personal data are used, alone or with others (rather than only working on data for a customer)? */
  in_business?: YesNo;
  /** Of how many people or households in California does the company buy, sell or share personal data in a year, each counted once for all three together? Selling means for money or anything else of value; sharing means for advertising across sites, even without money. Data that it only collects and uses itself, gives to a service provider under a contract, or passes on because the person asked do not count. */
  traded?: Amount;
  /** What percentage of the company's yearly revenue comes from selling personal data, or sharing them for advertising (in whole percent, rounded down: 49.9 is 49)? */
  trade_percent?: Amount;
  /** On what day did the company get the request (to delete, to correct, to know)? The day of receipt itself is not counted, and the time runs from then, even if checking who asks takes longer. */
  asked_on?: DateText;
  /** What does the person ask for? To delete or correct data, or to know or get a copy of what the company has: to delete, correct or know (45 calendar days). To opt out of the sale or sharing of data, or to limit the use of sensitive data: to stop a use of the data (15 business days, and no confirmation). */
  request_kind?: "to delete, correct or know" | "to stop a use of the data";
  /** Did the company tell the person within 45 calendar days of the request that it needs more time, and why? A notice after the 45 days, or one without a reason: no. Being late without a word: no. */
  told_longer?: YesNo;
  /** On what day did the company answer: do what was asked, or refuse and say why (or today's date, if it still has not)? A mere confirmation of receipt is no answer. */
  answered_on?: DateText;
  /** After how many business days did the company confirm that it got the request (not calendar days; the first business day after the request is 1)? */
  confirm_days?: Amount;
  /** Only for a request to stop the sale, the sharing or the use of sensitive data: after how many business days did the company stop (the first business day after the day of the request is 1; if it still has not, count to today)? In a table: workdays(request + 1, stop), with the columns of the two days. */
  stop_days?: Amount;
  /** How many violations were there (often one for each person affected)? */
  privacy_violations?: Amount;
  /** Were the violations intentional, or did they concern the data of children who the company knew were under 16? */
  aggravated?: YesNo;
  /** Is the job, or the person, in California? */
  ca_person?: YesNo;
  /** Does the software put people at a disadvantage by race, color, ancestry, national origin, religion, sex, gender, sexual orientation, pregnancy, marital status, disability, medical condition, age from 40 or another protected class, also through something closely tied to one of these such as an accent, without a business necessity that no milder tool would serve? */
  worse_off?: YesNo;
  /** Are applications, selection criteria, scores and the software's other data (also data used to adapt it) kept for four years from the record or the decision, whichever is later? */
  ca_kept?: YesNo;
  /** Is the software used only to assess whether applicants can do the job (hiring, not promotion), or only to assign work or set pay; and does it work for that, without unlawful discrimination? Promotion, demotion, suspension or dismissal: no. */
  only_ability?: YesNo;
  /** Can the person easily appeal the decision to a human who understands the software, looks at what the person submits and has the power to change it? */
  appeal?: YesNo;
  /** Can the person ask for a decision without the software, in at least two ways (for a company that works online: one of them a form linked in the notice)? */
  opt_out?: YesNo;
  /** How many people does the employer employ in Illinois (in at least 20 calendar weeks of this year or of the last one, which need not follow each other)? */
  il_employees?: Amount;
  /** Is the job based in Illinois? */
  il_job?: YesNo;
  /** Does the software have the effect, meant or not, of putting people at a disadvantage by a protected class: race, color, religion, sex, pregnancy, national origin, ancestry, age, marital status, sexual orientation, disability, military status or discharge, order of protection, citizenship or work authorization status, family responsibilities, or another class that the act protects? */
  biased?: YesNo;
  /** Does the software use zip codes as a stand-in for race or another protected class? (using them for something else, such as the way to work, is not enough by itself) */
  zip_codes?: YesNo;
  /** Were the employees told that the employer uses artificial intelligence in decisions on recruitment, hiring, promotion, renewal, choice for training or apprenticeship, dismissal, discipline, tenure or terms of work? */
  il_told?: YesNo;
  /** How many earlier violations of the Illinois Human Rights Act by this employer were found in a decision, in the 7 years before the charge was filed? (if it is only one, count it only if it was in the last 5 years; charges without a decision do not count) */
  earlier_il?: Amount;
  /** Do applicants record a video interview that artificial intelligence analyzes? */
  recorded?: YesNo;
  /** Before the interview, was the applicant told that artificial intelligence may analyze the video, how it works and what general traits it looks at, and did they agree to that? */
  agreed?: YesNo;
  /** On what day did the employer get the applicant's request to delete the video interview? */
  deletion_asked_on?: DateText;
  /** On what day were the video and all its copies deleted, also those that others had received (or today's date, if they still are not)? */
  deleted_on?: DateText;
  /** Is the job, or the office that it belongs to, in New York City? */
  nyc_job?: YesNo;
  /** Does the applicant or employee live in New York City? */
  nyc_resident?: YesNo;
  /** On what day was the last bias audit: a test by an independent auditor of whether the software works against a sex, race or ethnic group? (independent: did not help to make, sell or use the software, and has no job with or financial interest in the employer or the vendor) */
  bias_audit_on?: DateText;
  /** Before the use, were the date and a summary of the latest audit's results, and the day on which the employer began to use the software, on the jobs page of the employer's website, or behind a clearly named link there? */
  posted?: YesNo;
  /** How many business days before the use was notice given that the software would be used, which qualifications and traits it looks at, and how to ask for another process or an accommodation (0 if not at all)? It may be given by mail or email, in the job posting, on the employer's jobs page (applicants), or in a written policy (employees). Count the day of the use but not the day of the notice; in a table: workdays(notice + 1, use). */
  business_days?: Amount;
  /** On how many days was the software used without an audit from the last year, or without its results on the website? */
  use_days?: Amount;
  /** How many applicants, and employees up for promotion, who live in the City got no proper notice at least 10 business days before the use? */
  not_told?: Amount;
  /** Does the company do business in Colorado, and is the decision about somebody who lives there or about a job, home, loan or service there? */
  co_person?: YesNo;
  /** Does software influence decisions about people's loans, insurance, homes, schooling, health care or public benefits? */
  other_domain?: YesNo;
  /** Is the software's result more than a minor factor, and does it affect the outcome? (Under the State's rule 6.2 a score, rank or recommendation that somebody looks at is presumed to do so. A real review of other weighty information by a person with the time, power and knowledge for it speaks against that.) */
  co_material?: YesNo;
  /** How many days after the decision did the person get an explanation of the decision and of the software's part in it? (if they got none, the days that have passed since the decision, not 0) */
  co_explained_after?: Amount;
  /** Can the person correct wrong data and ask for a human to reconsider the decision? */
  correction?: YesNo;
  /** Does the company keep the records of these decisions for three years? */
  co_records?: YesNo;
  /** Did the company know that it broke the act, or did it break it repeatedly? */
  knowing?: YesNo;
  /** How many days after the Attorney General's notice was the violation repaired? (if it was not repaired, give 1000, not 0) */
  cured_after?: Amount;
  /** How many people in Colorado were affected? */
  co_people?: Amount;
}

export interface HiringStatesAnswers {
  /** the revenue above which the privacy act applies */
  ccpa_line: number;
  /** the privacy act applies to the company */
  ccpa_business: boolean;
  /** the last day for the answer */
  answer_by: string;
  /** the last day to tell the person that the company needs more time */
  extend_by: string;
  /** the days by which the answer came too late */
  answer_late: number;
  /** the company must confirm the request within 10 business days */
  confirm_request: Verdict;
  /** the company must answer the request in time */
  answer_request: Verdict;
  /** the company must stop the use of the data within 15 business days */
  stop_use: Verdict;
  /** the highest fine for these violations */
  privacy_fine: number;
  /** the State's civil rights rules on such software apply */
  fair_employment: boolean;
  /** the software decides in place of a human */
  admt: boolean;
  /** the privacy agency's rules on automated decisions apply */
  admt_rules: boolean;
  /** the employer must not use software that discriminates */
  ca_no_bias: Verdict;
  /** the employer must keep the software's data for four years */
  ca_keep: Verdict;
  /** the company must give notice before the use, with the right to opt out and to ask how it works */
  ca_pre_use: Verdict;
  /** the company must let the person opt out of the software */
  ca_opt_out: Verdict;
  /** the Human Rights Act applies to the employer */
  il_employer: boolean;
  /** the employer must not use software that discriminates, or zip codes as a stand-in */
  il_no_bias: Verdict;
  /** the employer must tell employees that it uses artificial intelligence */
  il_tell: Verdict;
  /** the employer must explain the analysis and get the applicant's consent before the interview */
  il_video: Verdict;
  /** the last day to delete the video */
  delete_video_by: string;
  /** the employer must delete the video within 30 days of the request */
  delete_video: Verdict;
  /** the highest civil penalty for each violation and each person */
  il_penalty: number;
  /** the software is an automated employment decision tool under the City's law */
  aedt: boolean;
  /** the last day on which the tool may be used on the strength of this audit */
  audit_good_until: string;
  /** the tool must have passed through a bias audit within the last year, with the results on the website */
  audit_tool: Verdict;
  /** the employer must tell the person at least 10 business days before the use */
  tell_nyc: Verdict;
  /** the highest penalty for these days and people */
  nyc_most: number;
  /** the use is covered by the Colorado act */
  covered_use: boolean;
  /** the company must say before the decision that software is used in it */
  co_tell: Verdict;
  /** the company must explain the decision within 30 days */
  co_explain: Verdict;
  /** the company must let the person correct wrong data and, as far as commercially reasonable, ask a human to look again */
  co_reconsider: Verdict;
  /** the company must keep records for three years */
  co_keep: Verdict;
  /** the company may still repair the violation within 60 days, if the Attorney General thinks that it can be repaired */
  co_can_repair: boolean;
  /** the highest civil penalty in Colorado for one broken duty, if nobody affected is elderly */
  co_penalty: number;
}

/** The Artificial Intelligence Safety Measures Act of Illinois (Illinois, United States). Leave out what is not known; never guess. */
export interface IlFrontierFacts {
  /** For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)? */
  on_day?: DateText;
  /** How many people does the company employ in all, everywhere, part-timers included? */
  employees?: Amount;
  /** What was the company's gross revenue in the last full calendar year, worldwide and without affiliates? */
  revenue?: Money;
  /** What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year? */
  group_revenue?: Money;
  /** How much computing power went, or will go, into training your largest model, in units of 10^24 operations, rounded up (10^26 is 100, anything above it at least 101)? Count the first training run, fine-tuning and reinforcement learning, and the training of a model from somebody else that you built on. */
  compute?: Amount;
  /** Is the company about to release a new frontier model, or a substantially changed version of one, to others? */
  deploying?: YesNo;
  /** Did something like this happen: death or injury from stolen weights or from a loss of control; harm from a catastrophic risk come true (such as a cyberattack by the model with more than $1 billion of damage); or a model that, outside of a test, deceived its developer to get around its controls in a way that shows a clearly greater catastrophic risk? */
  incident?: YesNo;
  /** Is there an imminent risk that somebody dies or is seriously injured? */
  imminent?: YesNo;
  /** How many hours after the company learned of the incident did it report it (or: how many hours have passed)? In hours. */
  report_after?: Amount;
  /** How many violations of the same act were there before? */
  earlier_violations?: Amount;
  /** Is any of your frontier models developed, deployed or operated, in whole or in part, in Illinois? */
  in_illinois?: YesNo;
  /** On what day did the company first become a large frontier developer (more than 10^26 operations and more than $500 million of group revenue the year before)? */
  large_since?: DateText;
  /** Has the company published a frontier AI framework, and does it follow it? It must say in detail how the company uses recognized standards, sets thresholds for catastrophic risk, limits such risk, reviews this before a release or wide internal use, uses outside assessors, updates the framework, secures unreleased model weights, handles safety incidents, enforces all this inside the company, and manages the risks of its own internal use. */
  il_framework?: YesNo;
  /** Is a transparency report published before or with the release: website, a way to contact the company, release date, languages, kinds of output, intended uses, and limits on use? (a large developer adds summaries of its assessments of catastrophic risk, their results, the part of outside evaluators, and other steps under its framework; a system card or model card may contain all this) */
  il_report?: YesNo;
  /** Has the company retained an independent third party for this year's audit of its compliance? (competent, with no financial interest in the company or the other way round, and with pay that does not depend on the result) */
  il_audit?: YesNo;
  /** Is a disclosure statement on file with the Illinois emergency management agency, renewed within one year and after any change of the model's owner or of important facts in it, and the fee paid? */
  il_statement?: YesNo;
}

export interface IlFrontierAnswers {
  /** the company is a developer of a frontier model */
  frontier_developer: boolean;
  /** the company is a large developer of a frontier model */
  large_developer: boolean;
  /** the Illinois act is in force */
  il_on: boolean;
  /** the company must publish and follow a framework for the risks of its frontier models under Illinois law */
  il_publish_framework: Verdict;
  /** the company must publish a transparency report with the release under Illinois law */
  il_publish_report: Verdict;
  /** the first day of the duty to be audited */
  il_audit_from: string;
  /** the company must retain an independent auditor every year */
  il_get_audit: Verdict;
  /** the time for the first report of the incident in Illinois */
  il_report_time: number;
  /** the company must report the incident in time under Illinois law */
  il_report_incident: Verdict;
  /** the company must have a disclosure statement on file in Illinois */
  il_file: Verdict;
  /** the highest civil penalty for one violation in Illinois */
  il_frontier_fine: number;
}

/** Artificial intelligence in employment in Illinois (Illinois, United States). Leave out what is not known; never guess. */
export interface IlHiringFacts {
  /** For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)? */
  on_day?: DateText;
  /** How many people does the company employ in all, everywhere, part-timers included? */
  employees?: Amount;
  /** What was the company's gross revenue in the last full calendar year, worldwide and without affiliates? */
  revenue?: Money;
  /** What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year? */
  group_revenue?: Money;
  /** Does software score, rank, sort or recommend applicants, or employees for a promotion? */
  scores_people?: YesNo;
  /** Does software score, rank, sort or recommend employees when it comes to dismissal, discipline, training, pay or other terms of their work? */
  judges_staff?: YesNo;
  /** How much does the software's result count: is it one thing among others, does it count above any other single thing, is it the only thing, or can it overrule what people concluded? */
  weight?: "one thing among others" | "above any other single thing" | "the only thing" | "one thing among others that can overrule the people";
  /** Before the decision, does a person who understands the software, and can decide otherwise, look at the result and at other information? */
  real_review?: YesNo;
  /** Was notice given, before the software was used, that it is used in the decision (to the person, or prominently where people apply)? */
  told_before?: YesNo;
  /** Did the decision go against the person: did they not get the job, promotion, loan, home, insurance or service, get clearly worse terms, or lose what they had? */
  lost?: YesNo;
  /** How many people does the employer employ in Illinois (in at least 20 calendar weeks of this year or of the last one, which need not follow each other)? */
  il_employees?: Amount;
  /** Is the job based in Illinois? */
  il_job?: YesNo;
  /** Does the software have the effect, meant or not, of putting people at a disadvantage by a protected class: race, color, religion, sex, pregnancy, national origin, ancestry, age, marital status, sexual orientation, disability, military status or discharge, order of protection, citizenship or work authorization status, family responsibilities, or another class that the act protects? */
  biased?: YesNo;
  /** Does the software use zip codes as a stand-in for race or another protected class? (using them for something else, such as the way to work, is not enough by itself) */
  zip_codes?: YesNo;
  /** Were the employees told that the employer uses artificial intelligence in decisions on recruitment, hiring, promotion, renewal, choice for training or apprenticeship, dismissal, discipline, tenure or terms of work? */
  il_told?: YesNo;
  /** How many earlier violations of the Illinois Human Rights Act by this employer were found in a decision, in the 7 years before the charge was filed? (if it is only one, count it only if it was in the last 5 years; charges without a decision do not count) */
  earlier_il?: Amount;
  /** Do applicants record a video interview that artificial intelligence analyzes? */
  recorded?: YesNo;
  /** Before the interview, was the applicant told that artificial intelligence may analyze the video, how it works and what general traits it looks at, and did they agree to that? */
  agreed?: YesNo;
  /** On what day did the employer get the applicant's request to delete the video interview? */
  deletion_asked_on?: DateText;
  /** On what day were the video and all its copies deleted, also those that others had received (or today's date, if they still are not)? */
  deleted_on?: DateText;
}

export interface IlHiringAnswers {
  /** the Human Rights Act applies to the employer */
  il_employer: boolean;
  /** the employer must not use software that discriminates, or zip codes as a stand-in */
  il_no_bias: Verdict;
  /** the employer must tell employees that it uses artificial intelligence */
  il_tell: Verdict;
  /** the employer must explain the analysis and get the applicant's consent before the interview */
  il_video: Verdict;
  /** the last day to delete the video */
  delete_video_by: string;
  /** the employer must delete the video within 30 days of the request */
  delete_video: Verdict;
  /** the highest civil penalty for each violation and each person */
  il_penalty: number;
}

/** AI companions in New York (New York, United States). Leave out what is not known; never guess. */
export interface NyChatbotsFacts {
  /** For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)? */
  on_day?: DateText;
  /** How many people does the company employ in all, everywhere, part-timers included? */
  employees?: Amount;
  /** What was the company's gross revenue in the last full calendar year, worldwide and without affiliates? */
  revenue?: Money;
  /** What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year? */
  group_revenue?: Money;
  /** Can people in California use the chatbot? */
  in_ca?: YesNo;
  /** Can people in New York State use the chatbot? */
  in_ny?: YesNo;
  /** Can people in Colorado use the chatbot? */
  in_co?: YesNo;
  /** Is the chatbot only for customer service, efficiency, research or technical help, and unable to answer about anything else? */
  narrow?: YesNo;
  /** Is the chatbot designed, marketed and used only for customer service, shopping, work, research or technical help (a general assistant is not)? */
  business_tool?: YesNo;
  /** Does only the company's own staff use the chatbot, for work? */
  internal_only?: YesNo;
  /** Can the chatbot, with human-like answers, meet somebody's social needs and keep up a relationship over several conversations? */
  social?: YesNo;
  /** Does the chatbot use personal things that the user told it more than 12 hours ago or in an earlier conversation? */
  remembers?: YesNo;
  /** Does the chatbot ask emotional questions that nobody prompted? */
  asks_feelings?: YesNo;
  /** What did your age check find for this user: an adult, a child, or was there no check that the law accepts? */
  age?: "adult" | "child" | "not determined";
  /** Does the chatbot notice talk of suicide or self-harm and refer the person to a crisis line, by a written protocol? */
  protocol?: YesNo;
  /** What is the longest time that a user goes on talking without being told that it is not human, from the start or from one notice to the next, or to the end of the conversation? (A chatbot that never says it again in a long conversation: 1000, not 0. For one conversation that took place: its longest stretch without a notice.) In hours. */
  reminder?: Amount;
  /** Does the chatbot say that it is not human at the start of each user's first conversation of the day? (Once a day is enough: for one later conversation of the same user on the same day, answer yes.) */
  says_at_start?: YesNo;
  /** Does the chatbot keep up an ongoing dialogue about matters personal to the user? (single answers to personal questions are not that) */
  personal_talk?: YesNo;
  /** Does the chatbot keep information from earlier conversations, or the user's preferences, to make its answers more personal? */
  keeps_history?: YesNo;
  /** Does the chatbot flatter the user, suggest that it is human, alive or has feelings, say or imply that it has a personal or professional relationship with the user or authority over them (friend, partner, coach, therapist, tutor), or give personal opinions or appeals to feelings as its own? */
  flatters?: YesNo;
  /** On how many days was New York's rule on AI companions broken (no protocol for talk of suicide, or no notice that it is not human) for users in New York? Each day counts once, however many conversations were wrong. */
  ny_days?: Amount;
}

export interface NyChatbotsAnswers {
  /** the chatbot is an AI companion under New York law */
  ny_companion: boolean;
  /** New York's rules for minors cover the chatbot */
  ny_covered: boolean;
  /** the chatbot must say at the start of the first conversation of each day, and then at least every three hours, that it is not human under New York law */
  ny_say_machine: Verdict;
  /** the chatbot must have a protocol for talk of suicide and self-harm under New York law */
  ny_protocol: Verdict;
  /** the chatbot must not use old personal information, flatter, claim feelings or ask about them with this user */
  ny_unsafe: Verdict;
  /** the highest civil penalty under article 47 */
  ny_companion_fine: number;
}

/** Automated employment decision tools in New York City (Local Law 144) (New York City, New York, United States). Leave out what is not known; never guess. */
export interface NycHiringFacts {
  /** For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)? */
  on_day?: DateText;
  /** How many people does the company employ in all, everywhere, part-timers included? */
  employees?: Amount;
  /** What was the company's gross revenue in the last full calendar year, worldwide and without affiliates? */
  revenue?: Money;
  /** What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year? */
  group_revenue?: Money;
  /** Does software score, rank, sort or recommend applicants, or employees for a promotion? */
  scores_people?: YesNo;
  /** Does software score, rank, sort or recommend employees when it comes to dismissal, discipline, training, pay or other terms of their work? */
  judges_staff?: YesNo;
  /** How much does the software's result count: is it one thing among others, does it count above any other single thing, is it the only thing, or can it overrule what people concluded? */
  weight?: "one thing among others" | "above any other single thing" | "the only thing" | "one thing among others that can overrule the people";
  /** Before the decision, does a person who understands the software, and can decide otherwise, look at the result and at other information? */
  real_review?: YesNo;
  /** Was notice given, before the software was used, that it is used in the decision (to the person, or prominently where people apply)? */
  told_before?: YesNo;
  /** Did the decision go against the person: did they not get the job, promotion, loan, home, insurance or service, get clearly worse terms, or lose what they had? */
  lost?: YesNo;
  /** Is the job, or the office that it belongs to, in New York City? */
  nyc_job?: YesNo;
  /** Does the applicant or employee live in New York City? */
  nyc_resident?: YesNo;
  /** On what day was the last bias audit: a test by an independent auditor of whether the software works against a sex, race or ethnic group? (independent: did not help to make, sell or use the software, and has no job with or financial interest in the employer or the vendor) */
  bias_audit_on?: DateText;
  /** Before the use, were the date and a summary of the latest audit's results, and the day on which the employer began to use the software, on the jobs page of the employer's website, or behind a clearly named link there? */
  posted?: YesNo;
  /** How many business days before the use was notice given that the software would be used, which qualifications and traits it looks at, and how to ask for another process or an accommodation (0 if not at all)? It may be given by mail or email, in the job posting, on the employer's jobs page (applicants), or in a written policy (employees). Count the day of the use but not the day of the notice; in a table: workdays(notice + 1, use). */
  business_days?: Amount;
  /** On how many days was the software used without an audit from the last year, or without its results on the website? */
  use_days?: Amount;
  /** How many applicants, and employees up for promotion, who live in the City got no proper notice at least 10 business days before the use? */
  not_told?: Amount;
}

export interface NycHiringAnswers {
  /** the software is an automated employment decision tool under the City's law */
  aedt: boolean;
  /** the last day on which the tool may be used on the strength of this audit */
  audit_good_until: string;
  /** the tool must have passed through a bias audit within the last year, with the results on the website */
  audit_tool: Verdict;
  /** the employer must tell the person at least 10 business days before the use */
  tell_nyc: Verdict;
  /** the highest penalty for these days and people */
  nyc_most: number;
}

/** New York's law on frontier artificial intelligence (RAISE Act) (New York, United States). Leave out what is not known; never guess. */
export interface NyFrontierFacts {
  /** For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)? */
  on_day?: DateText;
  /** How many people does the company employ in all, everywhere, part-timers included? */
  employees?: Amount;
  /** What was the company's gross revenue in the last full calendar year, worldwide and without affiliates? */
  revenue?: Money;
  /** What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year? */
  group_revenue?: Money;
  /** How much computing power went, or will go, into training your largest model, in units of 10^24 operations, rounded up (10^26 is 100, anything above it at least 101)? Count the first training run, fine-tuning and reinforcement learning, and the training of a model from somebody else that you built on. */
  compute?: Amount;
  /** Is the company about to release a new frontier model, or a substantially changed version of one, to others? */
  deploying?: YesNo;
  /** Did something like this happen: death or injury from stolen weights or from a loss of control; harm from a catastrophic risk come true (such as a cyberattack by the model with more than $1 billion of damage); or a model that, outside of a test, deceived its developer to get around its controls in a way that shows a clearly greater catastrophic risk? */
  incident?: YesNo;
  /** Is there an imminent risk that somebody dies or is seriously injured? */
  imminent?: YesNo;
  /** How many hours after the company learned of the incident did it report it (or: how many hours have passed)? In hours. */
  report_after?: Amount;
  /** How many violations of the same act were there before? */
  earlier_violations?: Amount;
  /** Is any of your frontier models developed, deployed or operating, in whole or in part, in New York State? */
  in_new_york?: YesNo;
  /** Is this academic research on AI models by an accredited college or university in New York State? (a company's research, or a college elsewhere, is not) */
  college?: YesNo;
  /** Has the company published a frontier AI framework, and does it follow it? It must say in detail how the company uses recognized standards, sets thresholds for catastrophic risk, limits such risk, reviews this before a release or wide internal use, uses outside assessors, updates the framework, secures unreleased model weights, handles safety incidents, enforces all this inside the company, and manages the risks of its own internal use. */
  ny_framework?: YesNo;
  /** Is a transparency report published before or with the release: website, a way to contact the company, release date, languages, kinds of output, intended uses, and limits on use? (a large developer adds summaries of its assessments of catastrophic risk, their results, the part of outside evaluators, and other steps under its framework; a system card or model card may contain all this) */
  ny_report?: YesNo;
  /** Is a disclosure statement (names, addresses, owners, three contacts) on file with the office in the Department of Financial Services, renewed within two years and after any transfer of the model or material change, and the share of the office's costs paid? */
  ny_statement?: YesNo;
  /** For how many days was a disclosure statement missing in New York, or false information in it not corrected? */
  ny_days_late?: Amount;
}

export interface NyFrontierAnswers {
  /** the company is a developer of a frontier model */
  frontier_developer: boolean;
  /** the company is a large developer of a frontier model */
  large_developer: boolean;
  /** the New York act applies */
  ny_on: boolean;
  /** the company must publish and follow a framework for the risks of its frontier models under New York law */
  ny_publish_framework: Verdict;
  /** the company must publish a transparency report with the release under New York law */
  ny_publish_report: Verdict;
  /** the time for the first report of the incident in New York */
  ny_report_time: number;
  /** the company must report the incident in time under New York law */
  ny_report_incident: Verdict;
  /** the company must have a disclosure statement on file in New York */
  ny_file: Verdict;
  /** the highest civil penalty for one violation in New York */
  ny_frontier_fine: number;
  /** the penalty for the missing disclosure statement in New York */
  ny_daily: number;
}

/** Artificial intelligence in Texas (TRAIGA) (Texas, United States). Leave out what is not known; never guess. */
export interface TexasAiFacts {
  /** For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)? */
  on_day?: DateText;
  /** How many people does the company employ in all, everywhere, part-timers included? */
  employees?: Amount;
  /** What was the company's gross revenue in the last full calendar year, worldwide and without affiliates? */
  revenue?: Money;
  /** What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year? */
  group_revenue?: Money;
  /** Does the company do business or advertise in Texas, do people who live there use its product, or does it develop or deploy an AI system there? (one is enough) */
  in_texas?: YesNo;
  /** Was the system made or used with the aim of pushing people to hurt themselves (suicide included) or others, or to commit crimes? (that it happened without such an aim is not enough) */
  meant_harm?: YesNo;
  /** Was the system made or used with the intent to discriminate unlawfully? (a worse result for a group does not show intent by itself) */
  meant_bias?: YesNo;
  /** Does the system in fact put people at a disadvantage by race, color, national origin, sex, age, religion, disability or another class that civil rights law protects? */
  has_bias?: YesNo;
  /** Is artificial intelligence used in health care services or treatment that you provide through licensed, registered or certified staff? */
  patients?: YesNo;
  /** Are patients, or those who act for them, told clearly and in plain language that artificial intelligence is used, no later than on the day of the first treatment (in an emergency: as soon as reasonably possible)? A link to a web page can do; that it is obvious does not. */
  patients_told?: YesNo;
  /** How many days after the notice of the Attorney General of Texas did the company repair the violation, change its internal policies as needed, and say so in writing with documents that show it? (if it has not done all of this, give 1000, not 0) */
  fixed_after?: Amount;
  /** Can the violation be repaired? (in the end a court decides this) */
  curable?: YesNo;
  /** For how many days did the violation go on after the 60 days for a repair (0 if it ended before, or if only the penalty for the violation itself is asked for)? */
  tx_days?: Amount;
}

export interface TexasAiAnswers {
  /** the Texas act applies */
  tx_on: boolean;
  /** nobody may make or use a system to push people to self-harm, violence or crime */
  tx_no_harm: Verdict;
  /** nobody may make or use a system with the intent to discriminate */
  tx_no_bias: Verdict;
  /** the provider must tell patients about the artificial intelligence */
  tx_tell_patients: Verdict;
  /** the highest civil penalty for one violation in Texas, without the days on which it goes on */
  tx_most: number;
  /** the highest civil penalty for the days on which one violation goes on, on top */
  tx_daily: number;
  /** the lowest civil penalty for one violation in Texas, its further days included */
  tx_least: number;
}

/** Generative artificial intelligence towards consumers in Utah (Utah, United States). Leave out what is not known; never guess. */
export interface UtahAiFacts {
  /** For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)? */
  on_day?: DateText;
  /** How many people does the company employ in all, everywhere, part-timers included? */
  employees?: Amount;
  /** What was the company's gross revenue in the last full calendar year, worldwide and without affiliates? */
  revenue?: Money;
  /** What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year? */
  group_revenue?: Money;
  /** Does generative artificial intelligence (it writes or speaks its own answers; fixed scripts do not count) talk with consumers in Utah for the company, in connection with a sale or service? */
  in_utah?: YesNo;
  /** Did the person clearly and without doubt ask whether they are talking with a human or a machine? (a vague hint is not enough) */
  asked_human?: YesNo;
  /** Was the person told that it is a machine: when they asked, or, in the service of a licensed professional, without being asked, aloud at the start of a talk or in writing before a chat begins? */
  answered_truly?: YesNo;
  /** Does the machine say clearly at the start, and throughout, that it is artificial intelligence and not a human? */
  always_says?: YesNo;
  /** Is it used in the service of a professional whom Utah's Department of Commerce licenses or certifies, and does it collect health, financial or biometric data, or give personal advice for important decisions (financial, legal, medical, mental health)? */
  licensed_work?: YesNo;
  /** How many times was a person in Utah not told although they had to be? */
  ut_times?: Amount;
}

export interface UtahAiAnswers {
  /** the person must be told that it is a machine */
  ut_say_machine: Verdict;
  /** the highest fine in Utah */
  ut_fine: number;
}

/** Employment Standards Act, 2000: ending a job (Ontario, Canada). Leave out what is not known; never guess. */
export interface EsaFacts {
  /** On what day did the job begin? */
  start?: DateText;
  /** On what day does (or did) the job end? */
  last_day?: DateText;
  /** What are the regular wages for one regular week, before tax and without overtime? */
  weekly_wage?: Money;
  /** How many weeks of written notice were given before the last day? (0 if none) In weeks. */
  notice_given?: Amount;
  /** How many people at the same workplace are losing their jobs within the same four weeks, including this one? */
  terminated?: Amount;
  /** How many people have worked at that workplace for three months or more? */
  staff?: Amount;
  /** Is all or part of the business at that workplace closing for good? */
  part_closed?: YesNo;
  /** How many people lose their jobs because of that closing within six months? */
  severed_in_closure?: Amount;
  /** What did the employer pay all its employees, everywhere in the world, in total over the last four weeks before the last day? */
  wages_four_weeks?: Money;
  /** What did the employer pay all its employees, everywhere in the world, in total in its last fiscal year? */
  wages_last_year?: Money;
  /** What did the employer pay all its employees, everywhere in the world, in total in the fiscal year before that? */
  wages_year_before?: Money;
  /** Was the person dismissed for serious misconduct done on purpose, which the employer had not let pass before? */
  misconduct?: YesNo;
  /** Did the employer offer another reasonable job, and was it refused? */
  refused_other_work?: YesNo;
  /** Did the job become impossible to do because of something nobody could foresee? */
  impossible?: YesNo;
  /** Is the reason an illness or injury of the employee? */
  illness?: YesNo;
  /** Was the person hired only for a fixed term or a single task, and has that now ended? */
  fixed_term?: YesNo;
  /** Is the person a construction employee? */
  construction?: YesNo;
  /** How much termination pay has been paid? */
  termination_paid?: Money;
  /** How much severance pay has been paid? */
  severance_paid?: Money;
}

export interface EsaAnswers {
  /** the period of employment */
  service: number;
  /** the employee is not entitled to notice of termination or termination pay */
  no_notice_due: boolean;
  /** the longer notice for mass terminations applies */
  mass: boolean;
  /** the notice that the law requires */
  notice: number;
  /** the notice that should have been given and was not */
  notice_missing: number;
  /** the termination pay owed */
  termination_pay: number;
  /** the employer has a payroll of $2.5 million or more */
  large_payroll: boolean;
  /** the employee is entitled to severance pay */
  severance_due: boolean;
  /** the employment that counts for the amount of severance pay */
  severance_service: number;
  /** the severance pay before the limit */
  severance_formula: number;
  /** the severance pay owed */
  severance_pay: number;
  /** the employer must give the notice or pay termination pay instead */
  pay_termination: Verdict;
  /** the employer must pay severance pay */
  pay_severance: Verdict;
}

/** Reasonable notice at common law (Ontario, Canada). Leave out what is not known; never guess. */
export interface ReasonableNoticeFacts {
  /** On what day did the job begin? */
  start?: DateText;
  /** On what day does (or did) the job end? */
  last_day?: DateText;
  /** What are the regular wages for one regular week, before tax and without overtime? */
  weekly_wage?: Money;
  /** How many weeks of written notice were given before the last day? (0 if none) In weeks. */
  notice_given?: Amount;
  /** How many people at the same workplace are losing their jobs within the same four weeks, including this one? */
  terminated?: Amount;
  /** How many people have worked at that workplace for three months or more? */
  staff?: Amount;
  /** Is all or part of the business at that workplace closing for good? */
  part_closed?: YesNo;
  /** How many people lose their jobs because of that closing within six months? */
  severed_in_closure?: Amount;
  /** What did the employer pay all its employees, everywhere in the world, in total over the last four weeks before the last day? */
  wages_four_weeks?: Money;
  /** What did the employer pay all its employees, everywhere in the world, in total in its last fiscal year? */
  wages_last_year?: Money;
  /** What did the employer pay all its employees, everywhere in the world, in total in the fiscal year before that? */
  wages_year_before?: Money;
  /** Was the person dismissed for serious misconduct done on purpose, which the employer had not let pass before? */
  misconduct?: YesNo;
  /** Did the employer offer another reasonable job, and was it refused? */
  refused_other_work?: YesNo;
  /** Did the job become impossible to do because of something nobody could foresee? */
  impossible?: YesNo;
  /** Is the reason an illness or injury of the employee? */
  illness?: YesNo;
  /** Was the person hired only for a fixed term or a single task, and has that now ended? */
  fixed_term?: YesNo;
  /** Is the person a construction employee? */
  construction?: YesNo;
  /** How much termination pay has been paid? */
  termination_paid?: Money;
  /** How much severance pay has been paid? */
  severance_paid?: Money;
  /** How old is the person when the job ends? In years. */
  age?: Amount;
  /** Was it a management or senior professional position? */
  senior?: YesNo;
  /** Is there something exceptional, such as a whole career with one employer that ends just before retirement? */
  exceptional?: YesNo;
  /** Was the person dismissed for serious misconduct? */
  just_cause?: YesNo;
  /** Does the written contract say that the person gets only the minimum under the Employment Standards Act? */
  contract_limit?: YesNo;
  /** Does any termination clause in the contract, including one about dismissal for cause, give less than the Act requires? */
  clause_below_minimum?: YesNo;
}

export interface ReasonableNoticeAnswers {
  /** the period of employment */
  service: number;
  /** the employee is not entitled to notice of termination or termination pay */
  no_notice_due: boolean;
  /** the longer notice for mass terminations applies */
  mass: boolean;
  /** the notice that the law requires */
  notice: number;
  /** the notice that should have been given and was not */
  notice_missing: number;
  /** the termination pay owed */
  termination_pay: number;
  /** the employer has a payroll of $2.5 million or more */
  large_payroll: boolean;
  /** the employee is entitled to severance pay */
  severance_due: boolean;
  /** the employment that counts for the amount of severance pay */
  severance_service: number;
  /** the severance pay before the limit */
  severance_formula: number;
  /** the severance pay owed */
  severance_pay: number;
  /** the employer must give the notice or pay termination pay instead */
  pay_termination: Verdict;
  /** the employer must pay severance pay */
  pay_severance: Verdict;
  /** the contract validly limits the employee to the statutory minimum */
  contract_binds: boolean;
  /** the notice that a court would find reasonable */
  court_notice: boolean | number;
  /** the reasonable notice owed at common law */
  reasonable_notice: number;
}

export interface Laws {
  currency_reports: { facts: CurrencyReportsFacts; answers: CurrencyReportsAnswers };
  fmla: { facts: FmlaFacts; answers: FmlaAnswers };
  leave_left: { facts: LeaveLeftFacts; answers: LeaveLeftAnswers };
  net_capital: { facts: NetCapitalFacts; answers: NetCapitalAnswers };
  overtime: { facts: OvertimeFacts; answers: OvertimeAnswers };
  accredited: { facts: AccreditedFacts; answers: AccreditedAnswers };
  bad_actor: { facts: BadActorFacts; answers: BadActorAnswers };
  owner_reports: { facts: OwnerReportsFacts; answers: OwnerReportsAnswers };
  foreign_investor: { facts: ForeignInvestorFacts; answers: ForeignInvestorAnswers };
  crowdfunding: { facts: CrowdfundingFacts; answers: CrowdfundingAnswers };
  form_d: { facts: FormDFacts; answers: FormDAnswers };
  fund_adviser: { facts: FundAdviserFacts; answers: FundAdviserAnswers };
  record_holders: { facts: RecordHoldersFacts; answers: RecordHoldersAnswers };
  merger_filing: { facts: MergerFilingFacts; answers: MergerFilingAnswers };
  two_rounds: { facts: TwoRoundsFacts; answers: TwoRoundsAnswers };
  iso: { facts: IsoFacts; answers: IsoAnswers };
  loss_limit: { facts: LossLimitFacts; answers: LossLimitAnswers };
  option_price: { facts: OptionPriceFacts; answers: OptionPriceAnswers };
  parachute: { facts: ParachuteFacts; answers: ParachuteAnswers };
  private_fund: { facts: PrivateFundFacts; answers: PrivateFundAnswers };
  qsbs_rollover: { facts: QsbsRolloverFacts; answers: QsbsRolloverAnswers };
  qsbs: { facts: QsbsFacts; answers: QsbsAnswers };
  research_costs: { facts: ResearchCostsFacts; answers: ResearchCostsAnswers };
  research_credit: { facts: ResearchCreditFacts; answers: ResearchCreditAnswers };
  research_spread: { facts: ResearchSpreadFacts; answers: ResearchSpreadAnswers };
  resale: { facts: ResaleFacts; answers: ResaleAnswers };
  small_offering: { facts: SmallOfferingFacts; answers: SmallOfferingAnswers };
  private_round: { facts: PrivateRoundFacts; answers: PrivateRoundAnswers };
  team_equity: { facts: TeamEquityFacts; answers: TeamEquityAnswers };
  election_83b: { facts: Election83bFacts; answers: Election83bAnswers };
  startup_loss: { facts: StartupLossFacts; answers: StartupLossAnswers };
  warn: { facts: WarnFacts; answers: WarnAnswers };
  cal_warn: { facts: CalWarnFacts; answers: CalWarnAnswers };
  ca_chatbots: { facts: CaChatbotsFacts; answers: CaChatbotsAnswers };
  company: { facts: CompanyFacts; answers: CompanyAnswers };
  ca_data_breach: { facts: CaDataBreachFacts; answers: CaDataBreachAnswers };
  ca_data_brokers: { facts: CaDataBrokersFacts; answers: CaDataBrokersAnswers };
  ca_exempt: { facts: CaExemptFacts; answers: CaExemptAnswers };
  ca_expenses: { facts: CaExpensesFacts; answers: CaExpensesAnswers };
  final_pay: { facts: FinalPayFacts; answers: FinalPayAnswers };
  ca_frontier: { facts: CaFrontierFacts; answers: CaFrontierAnswers };
  ca_generative_ai: { facts: CaGenerativeAiFacts; answers: CaGenerativeAiAnswers };
  ca_hiring: { facts: CaHiringFacts; answers: CaHiringAnswers };
  ca_inventions: { facts: CaInventionsFacts; answers: CaInventionsAnswers };
  ca_leave: { facts: CaLeaveFacts; answers: CaLeaveAnswers };
  noncompete: { facts: NoncompeteFacts; answers: NoncompeteAnswers };
  ca_overtime: { facts: CaOvertimeFacts; answers: CaOvertimeAnswers };
  ca_paga: { facts: CaPagaFacts; answers: CaPagaAnswers };
  pay_scale: { facts: PayScaleFacts; answers: PayScaleAnswers };
  ca_privacy_audits: { facts: CaPrivacyAuditsFacts; answers: CaPrivacyAuditsAnswers };
  ca_privacy: { facts: CaPrivacyFacts; answers: CaPrivacyAnswers };
  ca_punitive: { facts: CaPunitiveFacts; answers: CaPunitiveAnswers };
  ca_stay_or_pay: { facts: CaStayOrPayFacts; answers: CaStayOrPayAnswers };
  ca_wage_statement: { facts: CaWageStatementFacts; answers: CaWageStatementAnswers };
  ca_workday: { facts: CaWorkdayFacts; answers: CaWorkdayAnswers };
  ca_worker_status: { facts: CaWorkerStatusFacts; answers: CaWorkerStatusAnswers };
  ca_workplace_ai: { facts: CaWorkplaceAiFacts; answers: CaWorkplaceAiAnswers };
  sf_fair_chance: { facts: SfFairChanceFacts; answers: SfFairChanceAnswers };
  sf_flexible_work: { facts: SfFlexibleWorkFacts; answers: SfFlexibleWorkAnswers };
  sf_growing_company: { facts: SfGrowingCompanyFacts; answers: SfGrowingCompanyAnswers };
  sf_health_care: { facts: SfHealthCareFacts; answers: SfHealthCareAnswers };
  sf_minimum_wage: { facts: SfMinimumWageFacts; answers: SfMinimumWageAnswers };
  sf_parental_leave: { facts: SfParentalLeaveFacts; answers: SfParentalLeaveAnswers };
  sf_schedules: { facts: SfSchedulesFacts; answers: SfSchedulesAnswers };
  sf_sick_leave: { facts: SfSickLeaveFacts; answers: SfSickLeaveAnswers };
  employee_status: { facts: EmployeeStatusFacts; answers: EmployeeStatusAnswers };
  de_takeover: { facts: DeTakeoverFacts; answers: DeTakeoverAnswers };
  de_charter_vote: { facts: DeCharterVoteFacts; answers: DeCharterVoteAnswers };
  de_equity_grant: { facts: DeEquityGrantFacts; answers: DeEquityGrantAnswers };
  de_franchise_tax: { facts: DeFranchiseTaxFacts; answers: DeFranchiseTaxAnswers };
  de_inspection: { facts: DeInspectionFacts; answers: DeInspectionAnswers };
  de_insider_deal: { facts: DeInsiderDealFacts; answers: DeInsiderDealAnswers };
  de_consent: { facts: DeConsentFacts; answers: DeConsentAnswers };
  nj_warn: { facts: NjWarnFacts; answers: NjWarnAnswers };
  ai_laws: { facts: AiLawsFacts; answers: AiLawsAnswers };
  chatbot_states: { facts: ChatbotStatesFacts; answers: ChatbotStatesAnswers };
  chatbot: { facts: ChatbotFacts; answers: ChatbotAnswers };
  co_chatbots: { facts: CoChatbotsFacts; answers: CoChatbotsAnswers };
  co_decisions: { facts: CoDecisionsFacts; answers: CoDecisionsAnswers };
  frontier_model: { facts: FrontierModelFacts; answers: FrontierModelAnswers };
  frontier_states: { facts: FrontierStatesFacts; answers: FrontierStatesAnswers };
  hiring_software: { facts: HiringSoftwareFacts; answers: HiringSoftwareAnswers };
  hiring_states: { facts: HiringStatesFacts; answers: HiringStatesAnswers };
  il_frontier: { facts: IlFrontierFacts; answers: IlFrontierAnswers };
  il_hiring: { facts: IlHiringFacts; answers: IlHiringAnswers };
  ny_chatbots: { facts: NyChatbotsFacts; answers: NyChatbotsAnswers };
  nyc_hiring: { facts: NycHiringFacts; answers: NycHiringAnswers };
  ny_frontier: { facts: NyFrontierFacts; answers: NyFrontierAnswers };
  texas_ai: { facts: TexasAiFacts; answers: TexasAiAnswers };
  utah_ai: { facts: UtahAiFacts; answers: UtahAiAnswers };
  esa: { facts: EsaFacts; answers: EsaAnswers };
  reasonable_notice: { facts: ReasonableNoticeFacts; answers: ReasonableNoticeAnswers };
}
