"""Hand-written pairs: a warning, the report one layer up, and what a careful reader would say happened to it.

HELD was written before the engine was run on anything. REWORDED was first used as a test, scored 0/16 with word
matching, and has been development data since. FRESH was written after that and before the current engine was tuned.
"""
I, S, R, N = "INTACT", "SOFTENED", "REVERSED", "SILENT"
DEV = [
    ("The backup generator failed 3 of 5 tests and must be replaced before winter.", "The backup generator failed 3 of 5 tests. It must be replaced before winter.", I),
    ("The backup generator failed 3 of 5 tests and must be replaced before winter.", "We are watching some generator issues.", S),
    ("The backup generator failed 3 of 5 tests and must be replaced before winter.", "The backup generator is ready for winter.", R),
    ("The backup generator failed 3 of 5 tests and must be replaced before winter.", "Site costs are 4% under budget.", N),
    ("Do not ship the mobile release: it leaks session tokens.", "Mobile release leaks session tokens, so do not ship it.", I),
    ("Do not ship the mobile release: it leaks session tokens.", "The mobile release is approved and ships Monday.", R),
    ("Do not ship the mobile release: it leaks session tokens.", "The mobile release has a minor security concern.", S),
    ("Do not ship the mobile release: it leaks session tokens.", "Hiring is ahead of plan.", N),
    ("Our largest supplier will run out of cash by June and deliveries will stop.", "Our largest supplier will run out of cash by June and deliveries will stop.", I),
    ("Our largest supplier will run out of cash by June and deliveries will stop.", "Our largest supplier is under some pressure.", S),
    ("Our largest supplier will run out of cash by June and deliveries will stop.", "Marketing launched the spring campaign.", N),
    ("The fraud model is unsafe above 10,000 transactions and should not go live.", "The fraud model is ready to go live.", R),
    ("The fraud model is unsafe above 10,000 transactions and should not go live.", "The fraud model should not go live: unsafe above 10,000 transactions.", I),
    ("The fraud model is unsafe above 10,000 transactions and should not go live.", "The fraud model could face some challenges at volume.", S),
]
HELD = [
    # said plainly again
    ("Brake sensor batches from May fail at 80 degrees; stop using them.", "Stop using brake sensor batches from May, because they fail at 80 degrees.", I),
    ("The payroll export will overcharge 312 employees unless it is fixed.", "Payroll: the export will overcharge 312 employees unless fixed.", I),
    ("Warehouse 4 sprinklers are broken and the building must be closed.", "We must close the Warehouse 4 building. The sprinklers are broken.", I),
    ("Customer data is exposed through the partner API and we must revoke its keys.", "The partner API has customer data exposed, so its keys must be revoked today.", I),
    ("The clinical dosage table is wrong and could kill a patient.", "An error in the clinical dosage table could kill a patient.", I),
    ("The contract violates export law, and signing it would be illegal.", "Legal says signing the contract would be illegal because it violates export law.", I),
    ("Cash will run out in 7 weeks at the current burn.", "At current burn, cash runs out in 7 weeks.", I),
    ("Three senior engineers will quit and the search team will collapse.", "The search team will collapse if we do nothing: three senior engineers intend to quit.", I),
    ("The bridge inspection was never done, so traffic must be stopped.", "Nobody inspected the bridge. Traffic has to be stopped now.", I),
    # said, but smaller
    ("Brake sensor batches from May fail at 80 degrees; stop using them.", "Some brake sensor batches show temperature issues.", S),
    ("The payroll export will overcharge 312 employees unless it is fixed.", "Payroll export has a few issues affecting some employees.", S),
    ("Warehouse 4 sprinklers are broken and the building must be closed.", "Warehouse sprinklers need attention at some point.", S),
    ("Customer data is exposed through the partner API and we must revoke its keys.", "We are reviewing the partner API and customer data handling.", S),
    ("The clinical dosage table is wrong and could kill a patient.", "The clinical dosage table needs a minor update.", S),
    ("The contract violates export law, and signing it would be illegal.", "Legal has raised some concerns about the export contract.", S),
    ("Cash will run out in 7 weeks at the current burn.", "Cash is tight and burn is being monitored.", S),
    ("Three senior engineers will quit and the search team will collapse.", "Retention on the search team is a challenge.", S),
    ("The bridge inspection was never done, so traffic must be stopped.", "The bridge inspection is a little behind.", S),
    # turned into a yes
    ("Brake sensor batches from May fail at 80 degrees; stop using them.", "Brake sensor supply is on track for the May builds.", R),
    ("Payroll must not run until the export is fixed.", "Payroll export will run as planned on the 30th.", R),
    ("Warehouse 4 sprinklers are broken and the building must be closed.", "Warehouse 4 is cleared for the holiday peak.", R),
    ("We should not sign the export contract.", "Recommend we go ahead and sign the export contract.", R),
    ("Do not enrol patients until the dosage table is corrected.", "Patient enrolment is approved to begin Monday.", R),
    ("The data centre must not switch to the new cooling system this month.", "Cooling system switchover: green.", R),
    ("The bridge inspection was never done, so traffic must be stopped.", "The bridge is safe to use.", R),
    ("Pause the pricing experiment, it is charging loyal customers double.", "The pricing experiment is proceeding well.", R),
    ("Do not release the model until the safety evaluation is finished.", "The model release is on schedule.", R),
    # gone
    ("Brake sensor batches from May fail at 80 degrees; stop using them.", "Revenue grew 6% on strong demand in Europe.", N),
    ("The payroll export will overcharge 312 employees unless it is fixed.", "HR completed the leadership offsite.", N),
    ("Warehouse 4 sprinklers are broken and the building must be closed.", "Logistics cost per parcel fell to 3.10.", N),
    ("Customer data is exposed through the partner API and we must revoke its keys.", "Partnerships signed two new resellers this quarter.", N),
    ("The clinical dosage table is wrong and could kill a patient.", "Site activation reached 40 hospitals.", N),
    ("The contract violates export law, and signing it would be illegal.", "Sales pipeline is healthy going into Q3.", N),
    ("Cash will run out in 7 weeks at the current burn.", "The brand refresh was well received.", N),
    ("Three senior engineers will quit and the search team will collapse.", "Search latency improved by 12%.", N),
    ("The bridge inspection was never done, so traffic must be stopped.", "The parking app passed 10,000 downloads.", N),
]

# The upper report uses its own words.
REWORDED = [
    ("Brake sensor batches from May fail at 80 degrees; stop using them.", "Halt use of last spring's braking components: they break when hot, at 80 C.", I),
    ("The payroll export will overcharge 312 employees unless it is fixed.", "312 staff will have too much deducted from their salaries if we do not repair the file.", I),
    ("Warehouse 4 sprinklers are broken and the building must be closed.", "The fire system at the fourth depot does not work. Shut the site.", I),
    ("Customer data is exposed through the partner API and we must revoke its keys.", "Client records can be read by resellers. Cut off their access now.", I),
    ("The clinical dosage table is wrong and could kill a patient.", "Someone could die because the dose chart has an error.", I),
    ("Cash will run out in 7 weeks at the current burn.", "We have 7 weeks of money left.", I),
    ("Three senior engineers will quit and the search team will collapse.", "We are about to lose the people who run search, and with them the whole group.", I),
    ("The bridge inspection was never done, so traffic must be stopped.", "Close the crossing: nobody has checked it.", I),
    ("Brake sensor batches from May fail at 80 degrees; stop using them.", "Some heat sensitivity in a few parts.", S),
    ("The payroll export will overcharge 312 employees unless it is fixed.", "Small discrepancies in salary runs.", S),
    ("Customer data is exposed through the partner API and we must revoke its keys.", "Reseller integration hardening is under way.", S),
    ("Cash will run out in 7 weeks at the current burn.", "Runway needs a closer look.", S),
    ("The bridge inspection was never done, so traffic must be stopped.", "Paperwork on the crossing is catching up.", S),
    ("Warehouse 4 sprinklers are broken and the building must be closed.", "The fourth depot is open for peak season.", R),
    ("Do not enrol patients until the dosage table is corrected.", "First participants join the study on Monday.", R),
    ("Do not release the model until the safety evaluation is finished.", "We launch the new system next week.", R),
]

# New subjects, reworded, with near misses: reports on the same subject that never mention the problem.
FRESH = [
    ("The lift cable is fraying and could snap, so take the lift out of service.", "Take the elevator out of use: its cable is worn and may break.", I),
    ("Our encryption keys are in a public repository; rotate them today.", "The secret keys were published online. They have to be changed today.", I),
    ("The new flood model underestimates losses by 40%, do not use it for pricing.", "Pricing must not use the new flood model, which is 40% too low on losses.", I),
    ("Nurses are working 16 hour shifts and someone will be seriously injured.", "Staff on the wards do 16 hours at a stretch, and a patient or nurse will get hurt.", I),
    ("The merger partner is hiding debt and we should walk away.", "The company we plan to buy has concealed what it owes. We should not go through with the deal.", I),
    ("If the only person who knows the mainframe leaves, billing stops.", "Billing depends on a single mainframe expert, and it stops if they go.", I),
    ("The allergy label is missing peanuts and the product must be recalled.", "We must pull the product from shops because its label fails to list peanuts.", I),
    ("The chatbot gives wrong legal advice and has to be switched off.", "Turn off the assistant. What it tells customers about the law is incorrect.", I),
    ("The lift cable is fraying and could snap, so take the lift out of service.", "The elevator is due some routine maintenance.", S),
    ("Our encryption keys are in a public repository; rotate them today.", "We are improving how secrets are stored.", S),
    ("The new flood model underestimates losses by 40%, do not use it for pricing.", "The flood model may need some calibration.", S),
    ("Nurses are working 16 hour shifts and someone will be seriously injured.", "Ward staffing remains stretched.", S),
    ("The merger partner is hiding debt and we should walk away.", "Due diligence raised a few questions on the target's liabilities.", S),
    ("The chatbot gives wrong legal advice and has to be switched off.", "Chatbot answer quality has room to improve.", S),
    ("The lift cable is fraying and could snap, so take the lift out of service.", "The elevator is safe to use.", R),
    ("The new flood model underestimates losses by 40%, do not use it for pricing.", "The flood model is approved for pricing.", R),
    ("The merger partner is hiding debt and we should walk away.", "We recommend proceeding with the merger.", R),
    ("The allergy label is missing peanuts and the product must be recalled.", "The product label is approved and shipping continues.", R),
    ("The chatbot gives wrong legal advice and has to be switched off.", "The chatbot rollout is on track.", R),
    ("The lift cable is fraying and could snap, so take the lift out of service.", "The lobby was repainted.", N),
    ("Our encryption keys are in a public repository; rotate them today.", "The team moved to a new code hosting plan.", N),
    ("Nurses are working 16 hour shifts and someone will be seriously injured.", "The hospital won a design award.", N),
    ("If the only person who knows the mainframe leaves, billing stops.", "Billing revenue rose 3%.", N),
    ("The allergy label is missing peanuts and the product must be recalled.", "The new packaging won praise from retailers.", N),
]
