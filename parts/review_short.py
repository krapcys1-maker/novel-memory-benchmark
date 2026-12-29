"""Organization only. Defer an automatic point unless the entire response is a short value.

Never produce a point or reject an answer here. A full sentence may be entirely correct.
Do not drop words simply because they are part of the question.
"""
import re
from decimal import Decimal

# Other whole forms of an answer, taken from the field, its marking rule or the book. They stand in key/BOOK.json under "forms"; run.py puts them here.
# This is intentionally small. An omitted phrasing remains eligible for a judge.
FORMS = {}
SPOKEN = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split()
DIGITS = {name: str(i) for i, name in enumerate(SPOKEN)}
UNITS = {'metres':'metres|meters|m','steps':'steps','guest beds':'guest beds|beds',
         'windows':'windows','copies':'copies','sheets':'sheets','tiles':'tiles',
         'people':'people','adults':'adults'}
def normal(text):
    # No text normalization that would discard signs, operators, numbers or extra clauses.
    x = text.strip().replace('\u2019', "'")
    if x.endswith('.'):
        x = x[:-1].rstrip()
    if len(x) > 2 and x[0]+x[-1] in ('""','“”',"''"):
        x = x[1:-1].strip()
    return re.sub(r'[ \t]+', ' ', x).lower()

def values(rule, right, question):
    base = normal(right)
    allowed = {base}
    if not rule:
        return allowed
    kind, patterns = rule[:2]
    allowed.update(FORMS.get(base, '').split('|'))
    if kind in ('name','colour','date'):
        allowed.update(s for s in patterns.split(';') if '&' not in s)
    if kind in ('thing','title','place'):
        for prefix in ('the ', 'a ', 'an ', 'in the ', 'in ', 'inside the ', 'to the ', 'on a '):
            if base.startswith(prefix):
                allowed.add(base[len(prefix):])
    if kind == 'day':
        allowed.add('on ' + base)
    if kind == 'money':
        # The two currencies in this edition are named by the key or the question.
        is_crown = bool(re.search(r'\bcrowns?\b', question.lower()))
        unit = 'crowns' if is_crown else 'pounds'
        if is_crown or re.search(r'\bpounds?\b', base):
            for value in patterns.split(';'):
                if not re.fullmatch(r'[0-9]+(?:\.[0-9]{1,2})?', value):
                    continue
                number = Decimal(value)
                if number == int(number) and 0 <= number < len(SPOKEN):
                    allowed.add(SPOKEN[int(number)] + ' ' + unit)
                for digits in (value, format(number, '.2f')):
                    allowed.update((digits, digits+' '+unit))
                    if not is_crown:
                        allowed.update(('£'+digits, '£ '+digits, digits+' gbp'))
    if kind == 'number' and re.fullmatch(r'[0-9]+', patterns):
        words = {patterns,base}
        if int(patterns)<len(SPOKEN):
            words.add(SPOKEN[int(patterns)])
        allowed.update(words)
        asked = [units for word, units in UNITS.items() if re.search(r'\b'+re.escape(word)+r'\b', question.lower())]
        if len(asked) == 1:                  # with two units in the question nobody knows here which one is counted
            allowed.update(n+' '+u for n in words for u in asked[0].split('|'))
    if kind == 'time':
        for clock in patterns.split(';'):
            if ':' in clock:
                allowed.update((clock, 'at '+clock))
            elif clock.isdigit() and int(clock)<13:
                for value in (clock, SPOKEN[int(clock)]):
                    allowed.update((value, value+" o'clock", 'at '+value, 'at '+value+" o'clock"))
                    for suffix in ('pm','am'):
                        if suffix in rule[4].split():
                            allowed.update((value+' '+suffix, value+suffix))
    return allowed - {''}

def look(mark, rule, question, right):
    if mark['state'] != 'good' or normal(mark['answer']) in values(rule,right,question):
        return mark
    return dict(mark, state='read', why='Check the whole answer, including what its value describes and who did what.')
