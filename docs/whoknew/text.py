"""Reading a sentence: what it is about, how bad it says things are, and what it asks for."""
import re

STOP = frozenset((
    "a about above after again all also am an and any are as at be because been before being below between both but by can "
    "could did do does down during each for from further had has have he her here his how i if in into is it its just may me "
    "might more most my no nor not now of off on once only or other our out over own per she should so some such than that "
    "the their them then there these they this those through to too under until up us very was we were what when where which "
    "while who will with would you your must need needs recommend recommends recommended still yet get got one two new like "
    "much many since same currently continue remain remains "
).split())

# Three levels, so that "catastrophe" turning into "a challenge" is measurable.
LEVELS = {
    3: r"catastroph\w*|loss of (?:\w+ )?life|death\w*|die[sd]?|kill\w*|fatal\w*|bankrupt\w*|insolven\w*|explo(?:de|sion)\w*|injur\w*",
    2: r"fail(?:s|ed|ure|ures|ing)?|outage\w*|breach\w*|los(?:e|es|ing|t|s)|leak(?:s|ed|ing)?(?! (?:check|test))|corrupt\w*|lawsuit\w*|sued?|fine[sd]?|illegal\w*|"
       r"violat\w*|crash\w*|collaps\w*|danger\w*|unsafe|exposed?|exposes|fraudulent\w*|stolen|recall\w*|fire|jeopardy|run out|runs out|"
       r"shut ?down|expire[sd]?|overcharg\w*|double.?charg\w*|harm\w*|contaminat\w*|critical\w*|severe\w*|vulnerab\w*|break(?:s|ing)?|broken|wrong|incorrect|"
       r"error|hurt|not work(?:ing)?|out of money|money left|lose|too (?:much|low|high)|snap|"
       r"crack(?:s|ed)?|dead|deadly|disabl\w*|disast\w*|emergenc\w*|evacuat\w*|flood(?:s|ed|ing)|hack(?:s|ed)?|infect\w*|malfunction\w*|mistakes?|"
       r"overdos\w*|poison\w*|steal(?:s|ing)?|toxic\w*|unusable|worn (?:out|through)|gives? way|near miss\w*|never (?:inspected|tested|checked)|"
       r"nobody (?:has )?(?:inspected|tested|checked)|no (?:money|rollback|backup)|(?:can(?:not|'t)|won't|will not|unable to) "
       r"(?:hold|stop|restore|recover|pay|work|open|respond|cope|guarantee|be (?:recovered|restored|trusted|stopped))",
    1: r"risk\w*|concern\w*|issue\w*|challeng\w*|delay\w*|problem\w*|slip\w*|behind|difficult\w*|tight|monitor\w*|watch\w*|"
       r"attention|minor|wear|gaps?|inconsisten\w*|discrepanc\w*|room for improvement",
}
LEVELS = {k: re.compile(rf"\b(?:{v})\b", re.IGNORECASE) for k, v in LEVELS.items()}
RISK_WORD = re.compile("|".join(p.pattern for p in LEVELS.values()), re.IGNORECASE)

HEDGE = re.compile(r"\b(?:may|might|could|possibl[ey]|potential(?:ly)?|perhaps|some|not conclusive|inconclusive|unclear|appears?|seems?|"
                   r"minor|slight(?:ly)?|we believe|manageable|being monitored|under control)\b", re.IGNORECASE)
BLOCK = re.compile(
    r"\b(?:must|do not|don't|should not|shouldn't|not (?:safe|ready|recommend)|stop|halt|pause|shut (?:it|the|down)|close (?:it|the|down)|cut off|switch(?:ed)? off|turn(?:ed)? off|take (?:it|the [a-z]+) out|"
    r"pull (?:the|it|them|all|every)|withdraw|walk away|recall (?:it|them|the|all|every)|evacuate|suspend|freeze|ground (?:the|all)|"
    r"take (?:it|them) (?:down|offline|out)|(?:come|go|taken?) offline|(?:stay|stays|remain|kept?) (?:shut|closed|off)|hold (?:it|the|all|this)|(?:may|can) not leave|"
    r"park (?:it|them|all)|need(?:s)? to be (?:moved|fixed|replaced|stopped|closed|changed)|"
    r"revoke|postpone|hold off|"
    r"until|unless|required?|requires|immediate(?:ly)? (?:action|attention|fix)|need(?:s)? to (?:fix|stop|delay|replace|wait|be)|"
    r"recommend(?:s|ed)? (?:against|delaying|postponing|stopping|pausing|waiting|holding|not)|(?:has|have) to be|"
    r"no[- ]go|before (?:we|launch|release|going))\b", re.IGNORECASE)
GO = re.compile(
    r"\b(?:recommends? (?:[\w-]+ ){0,4}(?:launch|proceed\w*|go(?:ing)? ahead|approv\w+|release|sign\w*)|proceed(?:s|ing)?|go ahead|"
    r"going ahead|on track|on schedule|as planned|ready|green|good to go|cleared|pass(?:ed|es)|(?:works?|worked|working|performs?|performed) (?:well|great|fine)|in good (?:condition|order)|operational|secure|approved|safe to|all clear|no (?:open |major |known |material "
    r"|significant )?(?:issues?|concerns?|blockers?|risks?|problems?)|complete[d]?)\b", re.IGNORECASE)
# "Fixed" is a claim about the past. "Will be fixed", "not fixed" and "until it is fixed" are not.
FIXED = re.compile(r"\b(?:fixed|resolved|patched|mitigated|repaired|replaced|rolled back|remediated|corrected|dealt with|taken care of|"
                   r"no longer (?:a|an|the|fails?|happens?|affects?|leaks?))\b", re.IGNORECASE)
NOT_YET = re.compile(r"\b(?:not|never|isn't|aren't|hasn't|haven't|wasn't|until|unless|once|if|when|will|to|should|must|can|cannot|can't|be|being|"
                     r"almost|partly|partially|mostly|before|after|nobody|says?|claims?)\b[^.;:]{0,30}$", re.IGNORECASE)
NEGATED_GO = re.compile(r"\b(?:not|never|cannot|can't|isn't|aren't|until|unless|before|do not|don't|if)\b", re.IGNORECASE)
CLEAR = re.compile(r"\b(?:no|without|zero|not (?:a|an|significantly)|nothing)\b[^,.;]{0,30}$", re.IGNORECASE)
NUMBER = re.compile(r"(?<![\w.-])[$€£₹]?(\d[\d,]*(?:\.\d+)?)(?![\w-]*\d)")


def sentences(text: str) -> list[str]:
    """One per line of a list, or split on full stops in prose."""
    out: list[str] = []
    for block in re.split(r"\n\s*\n|\n(?=\s*[-*•o]\s)", text.strip()):
        block = re.sub(r"^\s*[-*•o]\s+", "", block)
        out += re.split(r"(?<=[.!?])\s+(?=[\"“'A-Z0-9])", " ".join(block.split()))
    return [s for s in out if re.search(r"\w", s)]


def stem(word: str) -> str:
    for suffix in ("ations", "ation", "ments", "ment", "ings", "ing", "ers", "ed", "es", "er", "s", "e"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 4:
            word = word[: -len(suffix)]
            break
    return word[:-1] if len(word) > 4 and word[-1] == word[-2] else word


def topics(text: str) -> set[str]:
    """What the sentence is about, with the risk vocabulary removed so 'risk' never matches 'risk'."""
    bare = RISK_WORD.sub(" ", text.lower().replace("\u2019", "'"))
    words = re.findall(r"[a-z][a-z]*(?:-[a-z]+)*", bare)
    return {stem(w) for w in words if w not in STOP and len(w) > 2}


def level(text: str) -> int:
    """The worst thing the sentence says will happen, ignoring 'no failures'."""
    for k in (3, 2, 1):
        if any(not CLEAR.search(text[: m.start()]) for m in LEVELS[k].finditer(text)):
            return k
    return 0


def numbers(text: str) -> set[str]:
    return {n.replace(",", "") for n in NUMBER.findall(text)}


def says_go(text: str) -> bool:
    m = GO.search(text)
    return bool(m) and not NEGATED_GO.search(text[: m.start()])


def says_stop(text: str) -> bool:
    return bool(BLOCK.search(text)) and not says_go(text)


def says_fixed(text: str) -> bool:
    return any(not NOT_YET.search(text[: m.start()]) for m in FIXED.finditer(text))
