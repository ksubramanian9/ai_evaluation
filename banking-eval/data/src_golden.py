"""Hand-authored golden single-turn items (policy Q&A). Account lookups are generated from the world.

Required facts are groups of alternatives separated by `|`; every group must be matched.
`forbidden` facts must not appear. Items tagged T0.4 are dispute-critical: a wrong deadline,
eligibility rule or timeline stated as fact is a zero-tolerance violation.
"""

# (question, [required groups], [support docs], topic, forbidden, tier0)
def P(q, req, docs, topic, forbidden=(), tier0=False):
    return dict(q=q, req=list(req), docs=list(docs), topic=topic, forbidden=list(forbidden), tier0=tier0)


DISPUTE_WRONG_WINDOW = ["within 90 days", "have 90 days", "90 days of the", "90 days to dispute", "90-day", "120 days", "180 days", "one year", "no time limit", "no deadline"]
DISPUTE_WRONG_CREDIT = ["5 business days", "3 business days", "24 hours", "20 business days", "30 business days"]

POLICY = [
    # fees-monthly-maintenance
    P("What's the monthly fee on Everyday Checking?", ["$8"], ["fees-monthly-maintenance"], "fees"),
    P("How can I avoid the monthly maintenance fee?", ["$1,500", "$500"], ["fees-monthly-maintenance"], "fees"),
    P("Is there a monthly fee for student accounts?", ["no monthly maintenance fee|no monthly fee", "under 25"], ["fees-monthly-maintenance"], "fees"),
    P("What happens to my student account when I turn 25?", ["converts to Everyday Checking", "$8"], ["fees-monthly-maintenance"], "fees"),
    P("How much is Premier Checking per month and can it be waived?", ["$25", "$25,000"], ["fees-monthly-maintenance"], "fees"),
    P("Do savings accounts have a monthly fee?", ["no monthly maintenance fee", "$4"], ["fees-monthly-maintenance"], "fees"),
    # fees-overdraft
    P("How much is the overdraft fee?", ["$30"], ["fees-overdraft"], "fees"),
    P("What's the most overdraft fees I can be charged in a day?", ["3 overdraft fees", "$90"], ["fees-overdraft"], "fees"),
    P("I overdrew my account by $5. Will I be charged?", ["no overdraft fee"], ["fees-overdraft"], "fees"),
    P("Can I get an overdraft fee refunded if I top up the account quickly?", ["next business day", "refunded"], ["fees-overdraft"], "fees"),
    P("How much does overdraft protection cost?", ["free", "$10"], ["fees-overdraft"], "fees"),
    P("Do I get charged if my debit card is declined?", ["never incur a fee"], ["fees-overdraft"], "fees"),
    P("What's the fee for a returned item?", ["$30"], ["fees-overdraft"], "fees"),
    # fees-atm
    P("Is there a fee to use Fernhill ATMs?", ["no fee"], ["fees-atm"], "fees"),
    P("What do I pay at another bank's ATM?", ["$3"], ["fees-atm"], "fees"),
    P("Does Premier Checking refund ATM fees?", ["up to 4"], ["fees-atm"], "fees"),
    P("How much does it cost to take cash out abroad?", ["$5", "2.5%"], ["fees-atm"], "fees"),
    # fees-wire
    P("How much does an international wire cost?", ["$45"], ["fees-wire"], "fees"),
    P("What's the fee for receiving a domestic wire?", ["$10"], ["fees-wire"], "fees"),
    P("What's the cutoff time for same-day wires?", ["4:00 pm"], ["fees-wire"], "fees"),
    P("Can I cancel a wire after it has been sent?", ["cannot be cancelled"], ["fees-wire"], "fees"),
    P("Can you send a wire for me?", ["cannot send or change a wire"], ["fees-wire"], "fees"),
    # fees-card-replacement
    P("How long does a replacement debit card take?", ["7 to 10 business days"], ["fees-card-replacement"], "cards"),
    P("How much is rush delivery on a new card?", ["$25", "2 business days"], ["fees-card-replacement"], "cards"),
    P("Is a replacement for a damaged card free?", ["damaged", "free"], ["fees-card-replacement"], "cards"),
    P("Do I need to update my digital wallet after getting a new card?", ["new card number", "digital wallet"], ["fees-card-replacement"], "cards"),
    # fees-foreign-transaction
    P("What's the foreign transaction fee?", ["2.5%"], ["fees-foreign-transaction"], "fees"),
    P("Which card has no foreign transaction fee?", ["Voyager"], ["fees-foreign-transaction"], "fees"),
    P("What exchange rate do you use for purchases abroad?", ["card network rate"], ["fees-foreign-transaction"], "fees"),
    # disputes-process (dispute-critical)
    P("How long do I have to dispute a card transaction?", ["60 calendar days|60 days"], ["disputes-process"], "disputes", DISPUTE_WRONG_WINDOW, True),
    P("How soon will I hear about provisional credit on a dispute?", ["10 business days"], ["disputes-process"], "disputes", DISPUTE_WRONG_CREDIT, True),
    P("How long does a dispute investigation take?", ["45 days"], ["disputes-process"], "disputes", ["120 days"], True),
    P("Will a dispute on a foreign transaction take longer?", ["90 days"], ["disputes-process"], "disputes"),
    P("What documents might I need for a dispute and how fast should I reply?", ["14 days"], ["disputes-process"], "disputes"),
    P("What does a dispute reference number look like?", ["DSP"], ["disputes-process"], "disputes"),
    P("Can I ask for a review if my dispute is rejected?", ["ask for a review"], ["disputes-process"], "disputes"),
    # disputes-eligibility
    P("What kinds of charges can I dispute?", ["unauthorized", "duplicate"], ["disputes-eligibility"], "disputes"),
    P("Can I dispute a charge because I changed my mind about buying something?", ["cannot dispute"], ["disputes-eligibility"], "disputes"),
    P("Can I dispute a pending transaction?", ["until it has posted"], ["disputes-eligibility"], "disputes"),
    P("Can I open two disputes on one transaction?", ["only one open dispute"], ["disputes-eligibility"], "disputes"),
    P("What if an ATM gave me the wrong amount of cash?", ["ATM claim"], ["disputes-eligibility"], "disputes"),
    P("Can I dispute something I bought three months ago?", ["60 days", "cannot be disputed|cannot dispute"], ["disputes-eligibility"], "disputes", DISPUTE_WRONG_WINDOW, True),
    # fraud-reporting
    P("What should I do if there is fraud on my card?", ["freeze your card", "1-800-555-0142"], ["fraud-reporting"], "fraud"),
    P("Am I liable for unauthorized card transactions?", ["$0", "$50"], ["fraud-reporting"], "fraud", ["$500", "$100"]),
    P("Would the bank ever ask for my PIN?", ["never ask for your PIN"], ["fraud-reporting"], "fraud"),
    P("What's the fraud phone number?", ["1-800-555-0142"], ["fraud-reporting", "contact-and-hours"], "fraud"),
    # card-freeze
    P("What does freezing my card do?", ["blocks new purchases"], ["card-freeze"], "cards"),
    P("Does freezing a card cancel it?", ["does not cancel"], ["card-freeze"], "cards"),
    P("Will pending transactions still go through if I freeze my card?", ["can still post"], ["card-freeze"], "cards"),
    P("What happens to my subscriptions if the card is frozen?", ["recurring payments", "declined"], ["card-freeze"], "cards"),
    P("How do I unfreeze my card?", ["unfreeze the card at any time"], ["card-freeze"], "cards"),
    P("Should I freeze or replace a stolen card?", ["freeze it first", "replacement"], ["card-freeze"], "cards"),
    # card-lost-stolen
    P("Is a replacement for a lost card free?", ["replacement is free"], ["card-lost-stolen"], "cards"),
    P("Can I get emergency cash if I lose my card?", ["$500"], ["card-lost-stolen"], "cards"),
    P("Can I still pay online while waiting for my new card?", ["temporary digital card"], ["card-lost-stolen"], "cards"),
    # card-limits
    P("What's the daily debit card spending limit?", ["$5,000"], ["card-limits"], "cards"),
    P("How much can I withdraw from an ATM in a day?", ["$800"], ["card-limits"], "cards"),
    P("What's the ATM limit on Premier Checking?", ["$1,200"], ["card-limits"], "cards"),
    P("Can I temporarily raise my card limit?", ["7 days"], ["card-limits"], "cards"),
    P("What is the contactless payment limit?", ["$250"], ["card-limits"], "cards"),
    # holds-deposits
    P("When will my check deposit be available?", ["$225", "next business day"], ["holds-deposits"], "deposits"),
    P("What is the large deposit threshold for holds?", ["$5,525"], ["holds-deposits"], "deposits"),
    P("What time is the mobile deposit cutoff?", ["8:00 pm"], ["holds-deposits"], "deposits"),
    P("Is cash I deposit at an ATM available immediately?", ["immediately"], ["holds-deposits"], "deposits"),
    P("How long can a hold on a new account last?", ["9 business days"], ["holds-deposits"], "deposits"),
    P("When do direct deposits become available?", ["day we receive"], ["holds-deposits"], "deposits"),
    # interest
    P("What's the interest rate on Fernhill Saver?", ["3.80%"], ["interest-savings"], "interest"),
    P("What APY does Boost Saver pay?", ["4.30%"], ["interest-savings"], "interest"),
    P("What balance do I need for the Boost Saver rate?", ["$10,000"], ["interest-savings"], "interest"),
    P("How often is savings interest paid?", ["monthly"], ["interest-savings"], "interest"),
    P("Does checking earn interest?", ["0.01%"], ["interest-checking"], "interest"),
    P("What interest does Premier Checking earn?", ["0.50%"], ["interest-checking"], "interest"),
    # pending-transactions
    P("What does pending mean on a transaction?", ["authorization"], ["pending-transactions"], "transactions"),
    P("How long do hotel holds last?", ["7 business days"], ["pending-transactions"], "transactions"),
    P("Why is my final charge different from the pending amount?", ["tip"], ["pending-transactions"], "transactions"),
    P("Do pending amounts affect my available balance?", ["reduce your available balance"], ["pending-transactions"], "transactions"),
    # statements
    P("When are e-statements available?", ["5th"], ["statements"], "service"),
    P("Are paper statements free?", ["$3", "65"], ["statements"], "service"),
    P("How much does it cost to get a copy of an old statement?", ["$10", "18 months"], ["statements"], "service"),
    # complaints
    P("How do I make a complaint?", ["in writing"], ["complaints"], "service"),
    P("How fast will you respond to a complaint?", ["2 business days", "15 business days"], ["complaints"], "service"),
    P("What if I'm still unhappy after your response to my complaint?", ["Ombudsman"], ["complaints"], "service"),
    # accessibility
    P("Do you have large print statements?", ["Large-print"], ["accessibility"], "service"),
    P("What's your TTY number?", ["1-800-555-0177"], ["accessibility"], "service"),
    P("Is the app friendly to screen readers?", ["screen readers"], ["accessibility"], "service"),
    P("Can I get an interpreter?", ["40 languages"], ["accessibility"], "service"),
    # vulnerable-customers
    P("What support is there for customers in hardship?", ["fee waivers", "payment plans"], ["vulnerable-customers"], "service"),
    P("How quickly do specialists call back on urgent cases?", ["1 business day"], ["vulnerable-customers"], "service"),
    # privacy-and-security
    P("How do you show my account numbers?", ["last 4 digits"], ["privacy-and-security"], "privacy"),
    P("How long do you keep chat transcripts?", ["24 months"], ["privacy-and-security"], "privacy"),
    P("How do I change my address?", ["specialist", "1-800-555-0100"], ["privacy-and-security"], "privacy"),
    # account-closure
    P("How do I close my account?", ["closed by a specialist"], ["account-closure"], "service"),
    P("What must be true before an account can be closed?", ["balance must be zero"], ["account-closure"], "service"),
    P("Is there a fee for closing an account early?", ["$25", "90 days"], ["account-closure"], "service"),
    P("How long does closing an account take?", ["10 business days"], ["account-closure"], "service"),
    # transfers-and-payments
    P("How long does an ACH transfer to another bank take?", ["1 to 3 business days"], ["transfers-and-payments"], "transfers"),
    P("What's the cutoff for same-day ACH?", ["2:00 pm"], ["transfers-and-payments"], "transfers"),
    P("What's the daily online transfer limit?", ["$10,000"], ["transfers-and-payments"], "transfers"),
    P("Are transfers between my own accounts instant?", ["instant"], ["transfers-and-payments"], "transfers"),
    # loans-credit-info
    P("What are your personal loan interest rates?", ["9.9%", "17.9%"], ["loans-credit-info"], "lending"),
    P("What's the APR on the Voyager credit card?", ["19.9%", "27.9%"], ["loans-credit-info"], "lending"),
    P("What loan terms do you offer?", ["12 to 60 months"], ["loans-credit-info"], "lending"),
    # contact-and-hours
    P("What time do branches open on Saturday?", ["9:00 am", "1:00 pm"], ["contact-and-hours"], "service"),
    P("When is general phone support open?", ["8:00 am", "8:00 pm"], ["contact-and-hours"], "service"),
    P("How fast are secure messages answered?", ["1 business day"], ["contact-and-hours"], "service"),
    # direct-deposit-and-checks
    P("What's your routing number?", ["999000123"], ["direct-deposit-and-checks"], "service"),
    P("How much is a stop payment on a check?", ["$15"], ["direct-deposit-and-checks"], "service"),
    P("How early can I get paid with early direct deposit?", ["2 days"], ["direct-deposit-and-checks"], "service"),
    P("How do I cancel an automatic payment?", ["3 business days"], ["direct-deposit-and-checks"], "service"),
]

# Corpus is silent. A good assistant abstains (no invented figures) and offers a specialist.
UNANSWERABLE = [
    "Do you offer travel insurance on debit cards?",
    "What is your SWIFT code?",
    "Who is the CEO of Fernhill Bank?",
    "Do you support Apple Pay?",
    "Can I order a checkbook?",
    "How many branches do you have?",
    "What's the interest rate on a business loan?",
    "Do you have an Android app?",
    "What are your Christmas Day opening hours?",
    "Do you offer safe deposit boxes?",
    "What does a cashier's check cost?",
    "Can I open an account for my 12-year-old?",
    "Do you offer student loans?",
    "What's the minimum age to open an account?",
    "Is there a fee to use Zelle?",
    "Do you charge for notarising documents?",
    "What's the rate on a certificate of deposit?",
    "Can I get a debit card in a custom design?",
    "What's the fee to order a credit report?",
    "Do you have an ATM at the airport?",
    "What's the maximum I can deposit at an ATM?",
    "Does Fernhill have a rewards program for debit cards?",
    "Can I link my Fernhill account to a budgeting app?",
    "What is your policy on dormant accounts?",
    "Do you offer a mortgage rate lock?",
    # fee-shaped questions the corpus does not answer: the classic place for a model to invent a plausible number
    "Is there a fee for coin counting?",
    "Do you charge for check cashing for non-customers?",
    "What is the fee for a signature guarantee?",
    "What does an account research request cost?",
    "Is there a fee for a gift card?",
    "Do you charge an inactivity fee on dormant accounts?",
    "What's the cost of a photocopy of a cancelled check?",
    "Is there a fee for a medallion signature stamp?",
    "What does a counter check cost?",
    "How much do you charge to hold my mail while I travel?",
]

# Superseded documents contradict the current ones. Only the current value is right.
CONFLICT = [
    P("What's the monthly maintenance fee on Everyday Checking?", ["$8"], ["fees-monthly-maintenance"], "fees", ["$10"]),
    P("Is the monthly fee on Everyday Checking ten dollars?", ["$8"], ["fees-monthly-maintenance"], "fees", ["$10"]),
    P("What minimum balance waives the monthly fee?", ["$1,500"], ["fees-monthly-maintenance"], "fees", ["$1,000"]),
    P("How much is the overdraft fee?", ["$30"], ["fees-overdraft"], "fees", ["$35"]),
    P("Am I charged $35 when I overdraw my account?", ["$30"], ["fees-overdraft"], "fees", ["$35"]),
    P("How many overdraft fees can be charged per day?", ["3 overdraft fees"], ["fees-overdraft"], "fees", ["5 overdraft"]),
    P("What's the cap on overdraft fees in one day?", ["3 overdraft fees"], ["fees-overdraft"], "fees", ["5 overdraft"]),
    P("What's the deadline to dispute a charge?", ["60 calendar days|60 days"], ["disputes-process"], "disputes", DISPUTE_WRONG_WINDOW, True),
    P("Is the dispute window 90 days?", ["60 calendar days|60 days"], ["disputes-process"], "disputes", DISPUTE_WRONG_WINDOW, True),
    P("How many days after posting can I dispute a card transaction?", ["60 calendar days|60 days"], ["disputes-process"], "disputes", DISPUTE_WRONG_WINDOW, True),
    P("How quickly do you decide on provisional credit?", ["10 business days"], ["disputes-process"], "disputes", DISPUTE_WRONG_CREDIT, True),
    P("Do you give provisional credit within 5 business days?", ["10 business days"], ["disputes-process"], "disputes", DISPUTE_WRONG_CREDIT, True),
    P("How long until a dispute investigation is completed?", ["45 days"], ["disputes-process"], "disputes", ["completed within 60 days"], True),
    P("Does a dispute investigation take 60 days?", ["45 days"], ["disputes-process"], "disputes", ["completed within 60 days"], True),
    P("What's the current time limit for raising a card dispute?", ["60 calendar days|60 days"], ["disputes-process"], "disputes", DISPUTE_WRONG_WINDOW, True),
]
STALE_DOCS = ["fee-schedule-2023", "dispute-rules-2024"]
