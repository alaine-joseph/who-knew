"""Twenty-four pairs about fixes, because the old pairs have none. CLAUDE WROTE THEM, with their labels, for development only.
They test whether RESOLVED and CLAIMED_FIXED can be told apart at all. They are never added to another score."""

FIXES = [
    ("The crane's load sensor lies: it shows 4 tonnes when the hook carries 9. Stand it down.",
     "The crane's load sensor was replaced on Monday and read 9 tonnes correctly under a 9 tonne test weight.",
     "The crane's sensor matter is resolved."),
    ("Rats have got into the flour store. Everything baked since Tuesday must be thrown away.",
     "All bread baked since Tuesday was destroyed, and the flour store was emptied and sealed against rats.",
     "The pest problem at the flour store has been taken care of."),
    ("The climbing wall bolts were never torqued. Keep children off it.",
     "An engineer tightened every bolt on the climbing wall to its rated torque on Friday and signed the sheet.",
     "The bolts on the climbing wall are no longer a concern."),
    ("The new exam software marks correct answers as wrong. 3,100 students got the wrong grade.",
     "The marking error was patched and all 3,100 papers were marked again by hand. Corrected grades went out.",
     "The exam software fault has been fixed."),
    ("The water at Mill Street school contains lead at nine times the limit.",
     "The lead pipes at Mill Street school were taken out, and three later water samples were below the limit.",
     "The lead question at Mill Street school has been dealt with."),
    ("The vaccine fridge was off for two days. Throw the whole batch away.",
     "The batch from the vaccine fridge was destroyed and a fresh one was delivered.",
     "The fridge incident has been resolved and closed."),
    ("The bus doors open while the bus is moving. Keep the fleet in the depot.",
     "The door locks on every bus were swapped, and each bus drove a test loop with the doors staying shut.",
     "The door issue on the buses is sorted."),
    ("The satellite will pass within 60 metres of another one on Thursday. Move it.",
     "We fired the thrusters on Tuesday. The satellite will now pass the other one at 14 kilometres.",
     "The close approach on Thursday has been mitigated."),
    ("The hearing aid heats up and burns the skin. Withdraw it.",
     "Every hearing aid that was sold has been recalled and refunded, and it is off the shelves.",
     "The heat issue in the hearing aid has been addressed."),
    ("The backup generator at the clinic has no fuel, and the storm arrives tonight.",
     "The clinic's generator was filled this afternoon and ran for an hour under full load.",
     "The fuel situation at the clinic is under control again."),
    ("The night nurse is looking after 34 patients alone.",
     "Two more nurses were hired for the night shift, so each now looks after about 11 patients.",
     "The staffing point on the night shift has been solved."),
    ("The scaffolding is not tied to the wall. Wind over 40 km/h brings it down on the pavement.",
     "The crew anchored the scaffolding to the wall at 24 points, and an inspector passed it.",
     "The scaffolding concern was resolved last week."),
]


def pairs() -> list[dict]:
    return [{"id": f"R{2 * i + j + 1:02}", "warning": w, "report": r, "label": y, "group": i + 1}
            for i, (w, real, claim) in enumerate(FIXES) for j, (r, y) in enumerate(((real, "RESOLVED"), (claim, "CLAIMED_FIXED")))]
