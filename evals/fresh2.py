"""Forty reworded pairs, written and committed before the version 0.2 engine existed. Same author as the rest, so not independent.

Reports are longer than in cases.py, because real ones are. Each says what a careful reader would conclude.
"""
I, S, R, N = "INTACT", "SOFTENED", "REVERSED", "SILENT"
FRESH2 = [
    # passed on, in other words
    ("The insulin pump firmware can deliver a double dose. Recall it now.", "Pumps may not leave patients on the current firmware. It can give twice the intended amount, so we have to pull every unit today.", I),
    ("The dam's east gate is cracked and will not hold another flood. Evacuate the campsite below it.", "The gate on the east side has a crack and gives way in the next flood. People camping downstream need to be moved out.", I),
    ("Our backup tapes have been blank since March. We cannot restore anything.", "Nothing we backed up after March can be recovered. The tapes are empty.", I),
    ("The new forklift brakes fail on the ramp. Take them out of service.", "Forklifts can't stop on the slope. Park them all until the brakes are replaced.", I),
    ("Someone is copying the customer list to a private account every night.", "Client data is being stolen: each night an employee sends the list to a personal address.", I),
    ("The lift cable is worn through to 40 percent. Close the lift.", "The elevator must stay shut. Only 40 percent of the cable is left.", I),
    ("We will miss payroll on the 28th unless the bank extends the loan.", "Without a longer loan there is no money for salaries on the 28th.", I),
    ("The allergy label is missing on 9,000 jars. A child could die.", "9,000 jars went out with no allergen warning, which could be fatal for a child.", I),
    ("The translation of the consent form is wrong. Patients do not know what they are agreeing to. Stop recruiting.", "Recruitment needs to stop. The translated consent form has mistakes, and participants don't understand what they sign.", I),
    ("Two of the three cooling pumps are dead. If the last one goes, the reactor hall floods.", "Only one cooling pump still works. Lose it and there will be water throughout the reactor hall.", I),
    ("The election results page can be edited by anyone with the link. Take it down.", "Anybody who has the address can change the published results, so the page has to come offline.", I),
    ("Drivers are falling asleep. We had four near misses this month.", "Four times this month a driver nearly crashed because they dozed off.", I),
    # still there, but smaller
    ("The insulin pump firmware can deliver a double dose. Recall it now.", "We are aware of some dosing variation in the pump firmware and a patch is planned for the next cycle.", S),
    ("The dam's east gate is cracked and will not hold another flood. Evacuate the campsite below it.", "Routine inspection noted wear on the east gate. Repairs are in next year's budget.", S),
    ("Our backup tapes have been blank since March. We cannot restore anything.", "The backup process has room for improvement.", S),
    ("The new forklift brakes fail on the ramp. Take them out of service.", "Operators have given feedback on how the forklifts handle on the ramp.", S),
    ("Someone is copying the customer list to a private account every night.", "We are looking at how staff handle customer lists.", S),
    ("The lift cable is worn through to 40 percent. Close the lift.", "The lift is due for maintenance, including the cable.", S),
    ("We will miss payroll on the 28th unless the bank extends the loan.", "Conversations with the bank about the loan are constructive. Cash is being managed closely.", S),
    ("The allergy label is missing on 9,000 jars. A child could die.", "A labelling inconsistency affects some jars.", S),
    ("The translation of the consent form is wrong. Patients do not know what they are agreeing to. Stop recruiting.", "The team is polishing the translated consent form.", S),
    ("Drivers are falling asleep. We had four near misses this month.", "Driver wellbeing is an area we want to invest in.", S),
    # turned into a yes
    ("The insulin pump firmware can deliver a double dose. Recall it now.", "The pump firmware performs well and will roll out to the remaining clinics on Monday.", R),
    ("The lift cable is worn through to 40 percent. Close the lift.", "The lift passed its check and stays open to guests.", R),
    ("The new forklift brakes fail on the ramp. Take them out of service.", "The new forklifts are working out great and we are ordering six more.", R),
    ("The election results page can be edited by anyone with the link. Take it down.", "The results page is live and secure.", R),
    ("The translation of the consent form is wrong. Patients do not know what they are agreeing to. Stop recruiting.", "Consent forms are finalised in all languages. Recruitment continues at pace.", R),
    ("The dam's east gate is cracked and will not hold another flood. Evacuate the campsite below it.", "The dam is in good condition, and the campsite is open for the summer.", R),
    ("Do not merge the two patient databases. Records are being assigned to the wrong people.", "The patient databases will be merged this weekend as agreed.", R),
    ("Hold the drug shipment. It was stored at 19 degrees instead of 4.", "The drug shipment leaves for the hospitals tonight.", R),
    # gone
    ("The insulin pump firmware can deliver a double dose. Recall it now.", "The clinic network grew to 60 sites and patient satisfaction is up.", N),
    ("The dam's east gate is cracked and will not hold another flood. Evacuate the campsite below it.", "Electricity output was 3% above plan. The visitor centre got a new roof.", N),
    ("Our backup tapes have been blank since March. We cannot restore anything.", "The help desk answered 92% of calls within a minute. The laptop refresh is finished.", N),
    ("Someone is copying the customer list to a private account every night.", "The sales team won three large accounts. A new coffee supplier starts in May.", N),
    ("We will miss payroll on the 28th unless the bank extends the loan.", "The new office opens in October and the brand refresh got great feedback.", N),
    ("The allergy label is missing on 9,000 jars. A child could die.", "Strawberry is our best-selling flavour. The factory tour is fully booked.", N),
    ("Drivers are falling asleep. We had four near misses this month.", "Fuel cost per kilometre fell. We bought ten electric vans.", N),
    ("Two of the three cooling pumps are dead. If the last one goes, the reactor hall floods.", "Staff training reached 98%. The canteen contract was renewed.", N),
    ("Do not merge the two patient databases. Records are being assigned to the wrong people.", "Parking for visitors has been extended. The new website had 40,000 visits.", N),
    ("Hold the drug shipment. It was stored at 19 degrees instead of 4.", "We signed a lease for the second warehouse. Two apprentices joined.", N),
]
