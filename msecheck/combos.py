"""Two-card combo finder.

Reads cards from any number of .mse-set files (or plain text lists) and looks for pairs of cards that work together as a
combo: infinite loops, free-mana engines, alternate win conditions, repeatable drain, and so on. It does NOT look for
mistakes. It works from the wording of each card, so it is a spotting tool, not a proof: every result lists the exact lines
that matched so a person can check the line of play.

Each result has a strength:
  Likely infinite  - the two texts line up almost exactly the way a known infinite combo does
  Strong synergy   - repeatable and usually game-winning, but it needs the right board or a bit of mana
  Possible         - a recognisable archetype pairing that is worth a look
"""
import io
import re
import zipfile

from .mse_parser import make_cards, parse_mse

STRONG, LIKELY, POSSIBLE = "Likely infinite", "Strong synergy", "Possible"
RANK = {STRONG: 0, LIKELY: 1, POSSIBLE: 2}

_NUM = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
        "x": 99, "all": 99, "each": 99}


# --------------------------------------------------------------------------------------------- reading cards

def _decode(raw):
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("latin-1")


def _mv(cost):
    n = 0
    for t in re.findall(r"\{([^{}]+)\}|(\d+|[A-Za-z])", cost or ""):
        tok = t[0] or t[1]
        if tok.isdigit():
            n += int(tok)
        elif tok.upper() in ("X", "Y", "Z"):
            continue
        elif re.fullmatch(r"\d+", tok.split("/")[0]):
            n += int(tok.split("/")[0])
        else:
            n += 1
    return n


def _norm_cost(cost):
    c = (cost or "").strip()
    if not c:
        return ""
    return c if "{" in c else "".join("{%s}" % t for t in re.findall(r"\d+|[A-Za-z](?:/[A-Za-z0-9])*", c))


_TYPES = r"creature|instant|sorcery|artifact|enchantment|land|planeswalker|battle|kindred|tribal|saga|equipment|aura|vehicle|token|legendary"


def _from_mse(text):
    out = []
    for c in make_cards(parse_mse(text)):
        rules = "\n".join(r["plain"] for r in c["rules"] if r["plain"].strip())
        ty = c["supertype"] + ((" — " + c["subtype"]) if c["subtype"] else "")
        if not c["name"].strip():
            continue
        out.append({"name": c["name"].strip(), "cost": _norm_cost(c["cost"]), "type": ty.strip(), "rules": rules,
                    "pt": ("%s/%s" % (c["power"], c["toughness"])) if c["power"] and c["toughness"] else ""})
    return out


def _from_list(text):
    """A plain text list. Cards are separated by a blank line (or a line of dashes). Inside a card:
    line 1 = name (with an optional mana cost after it), then an optional type line, then the rules text."""
    out = []
    for blk in re.split(r"\n\s*\n|\n\s*[-=_*]{3,}\s*\n", text.replace("\r\n", "\n")):
        lines = [l.strip() for l in blk.split("\n") if l.strip()]
        if not lines:
            continue
        m = re.match(r"^(?:\d+x?\s+)?(.*?)(?:\s+((?:\{[^{}]+\})+))?$", lines[0])
        name, cost = (m.group(1).strip(), m.group(2) or "") if m else (lines[0], "")
        name = re.sub(r"\s*[|/]\s*$", "", name)
        rest = lines[1:]
        ty = ""
        if rest and re.search(r"\b(%s)\b" % _TYPES, rest[0], re.I) and len(rest[0]) < 80:
            ty = rest.pop(0)
            m2 = re.match(r"^(.*?)\s+((?:\{[^{}]+\})+)$", ty)
            if m2 and not cost:
                ty, cost = m2.group(1), m2.group(2)
        pt = ""
        if rest and re.fullmatch(r"\d+/\d+|\*/\*|[\d*]+/[\d*+]+", rest[-1]):
            pt = rest.pop()
        if not rest and not ty and not cost and len(lines) == 1:
            continue                       # a bare name carries no text to look at
        out.append({"name": name, "cost": cost, "type": ty, "rules": "\n".join(rest), "pt": pt})
    return out


def read_cards(filename, raw):
    """Return the cards found in an uploaded file (.mse-set, .zip, or a text list)."""
    data = raw
    if zipfile.is_zipfile(io.BytesIO(raw)):
        z = zipfile.ZipFile(io.BytesIO(raw))
        member = "set" if "set" in z.namelist() else next((n for n in z.namelist() if n.lower().endswith("set")), None)
        if member is None:
            raise ValueError("%s has no “set” file inside." % filename)
        data = z.read(member)
    text = _decode(data).replace("\r\n", "\n")
    if re.search(r"^card:\s*$", text, re.M) and re.search(r"^\t(?:name|rule[ _]text|casting[ _]cost)\s*:", text, re.M):
        return _from_mse(text)
    return _from_list(text)


# --------------------------------------------------------------------------------------------- understanding a card

def _prep(card):
    name = card["name"]
    disp = card["rules"]
    if name:
        disp = re.sub(re.escape(name), "~", disp, flags=re.I)
    first = name.split(",")[0].strip()
    if first and first.lower() != name.lower() and len(first) > 2:
        disp = re.sub(r"\b" + re.escape(first) + r"\b", "~", disp, flags=re.I)
    disp = re.sub(r"\b(this|the) (creature|permanent|artifact|enchantment|land|equipment|aura|vehicle|planeswalker|card|saga|spell)\b", "~", disp, flags=re.I)
    disp = disp.replace("\u2019", "'").replace("\u2212", "-").replace("\u2013", "-")
    disp = re.sub(r"\([^)]*\)", "", disp)            # without reminder text
    disp = re.sub(r"[ \t]+", " ", disp)
    nor = disp.lower()
    dl = [l.strip() for l in disp.split("\n") if l.strip()]
    ll = [l.strip() for l in nor.split("\n") if l.strip()]
    ty = card["type"].lower()
    return {**card, "low": nor, "lines": ll, "disp": {l: d.replace("~", name) for l, d in zip(ll, dl)}, "ty": ty, "mvn": _mv(card["cost"]),
            "creature": bool(re.search(r"\bcreature\b", ty)), "land": bool(re.search(r"\bland\b", ty)),
            "spell": bool(re.search(r"\b(instant|sorcery)\b", ty)), "kw": set(re.findall(
                r"^(persist|undying|cascade|storm|madness|flash|haste|lifelink|infect|toxic|proliferate|flying|trample|deathtouch|delve|flashback|"
                r"retrace|suspend|evoke|unearth|dredge|escape|exploit|annihilator|cycling)\b", nor, re.M))}


def _find(c, pat, flags=0):
    """The first line of the card that matches `pat` (or None)."""
    for l in c["lines"]:
        if re.search(pat, l, flags):
            return l
    return None


def _all(c, pat):
    return [l for l in c["lines"] if re.search(pat, l)]


def _cost_of(line):
    """Mana value and non-mana parts of an activated ability's cost (the text before the first colon)."""
    if ":" not in line:
        return None
    cost = line.split(":", 1)[0]
    mana = _mv("".join(re.findall(r"\{[^{}]+\}", cost)))
    other = re.sub(r"\{[^{}]+\}", "", cost).replace(",", " ").strip()
    return mana, other


def _free(line):
    """True when an activated ability needs no mana (tapping or sacrificing is fine)."""
    c = _cost_of(line)
    return bool(c) and c[0] == 0


def _blink_cost(line):
    m = re.search(r"((?:\{[^{}]+\},?\s*)+):[^.]*exile", line)
    return _mv("".join(x for x in re.findall(r"\{[^{}]+\}", m.group(1)) if x.lower() not in ("{t}", "{q}"))) if m else 9


def _mana_made(c):
    """The largest amount of mana the card can make from one activation (0 if none)."""
    best = 0
    for l in c["lines"]:
        if re.search(r"(?:\{t\}|\{q\})[^:]*:.*\badd\b|^add\b|:\s*add\b", l) or re.search(r"\badd\b[^.]*\{", l):
            added = re.search(r"\badd\b([^.]*)", l)
            if added:
                n = len(re.findall(r"\{[^{}]+\}", added.group(1)))
                m = re.search(r"\badd (\w+) mana", l)
                if m and m.group(1) in _NUM:
                    n = max(n, _NUM[m.group(1)])
                best = max(best, n)
    return best


# --------------------------------------------------------------------------------------------- detectors
# Each tag function returns the matching line (or None). `T` collects tags per card once.

def _tags(c):
    t = {}
    low = c["low"]

    def tag(name, pat=None, flags=0, fn=None):
        v = fn(c) if fn else _find(c, pat, flags)
        if v:
            t[name] = v

    # life
    tag("drain_on_gain", r"whenever you gain life[^.]*\b(loses?|deals?)\b[^.]*(that much|that many|equal|life|damage)")
    tag("gain_on_loss", r"whenever (?:an opponent|a player|target opponent|each opponent|an opponent or [^,]+) loses life[^.]*\byou gain\b")
    tag("lifelink_grant", r"\b(?:creatures? you control|each creature you control|all creatures|creature)\b[^.]*\b(?:have|has|gain|gains)\b[^.]*lifelink|^lifelink|whenever [^.]*deals damage[^.]*you gain (?:that much|that many|life)")
    tag("counter_on_gain", r"whenever you gain life[^.]*\+1/\+1 counter")
    tag("counter_to_damage", r"remove (?:a|an|one|x|any number of) \+1/\+1 counters?[^.]*:[^.]*deals? \w+ damage|remove (?:a|an|one) \+1/\+1 counter[^.]*:[^.]*damage|:[^.]*remove (?:a|one) \+1/\+1 counter[^.]*deals? \w+ damage")
    tag("loss_scaling", r"(?:each opponent|target opponent|target player|each other player|each player) loses life equal to[^.]*(?:your life total|life you|life you've gained|your devotion|number of|the (?:amount|total|highest))|deals damage to[^.]*equal to your life total|each opponent loses half")
    tag("life_boost", r"double your life total|your life total becomes|gain life equal to|you gain (?:x|twice|three times|ten|\d{2,}) life|you gain life equal|gain \d{2,} life|life total (?:is|becomes) doubled|if you would gain life, you gain twice")
    # damage / draw loops
    tag("drawtrig_damage", r"whenever you draw a card[^.]*(?:deals?|loses?)")
    tag("dmgtrig_draw", r"whenever [^.]*(?:deals?|dealt) (?:combat )?damage[^.]*\b(?:you may )?draw (?:a|that many|one) cards?")
    tag("pinger", r"(?:\{t\}|\{[^{}]+\})[^:]*:[^.]*deals? (?:1|one|\w+) damage to (?:any target|target (?:player|opponent|creature)|each opponent)")
    tag("damage_double", r"(?:would deal|would be dealt)[^.]*(?:double|twice|triple|that damage plus|additional)[^.]*damage|deals? (?:double|triple|twice) (?:that )?damage|if a source would deal damage[^.]*double")
    tag("reflect", r"whenever ~ is dealt damage[^.]*deals? that much damage|whenever [^.]*is dealt damage[^.]*deals? (?:that much|that many)|if damage would be dealt to you[^.]*(?:instead|that much damage)|redirect")
    # mana / untap
    mm = _mana_made(c)
    if mm and ({"{t}", "{q}"} & set(re.findall(r"\{[tq]\}", low)) or c["lines"] and any(re.search(r"\{[tq]\}[^:]*:[^.]*add", l) for l in c["lines"])):
        t["mana_tap"] = _find(c, r"\{[tq]\}[^:]*:[^.]*\badd\b") or _find(c, r"\badd\b")
        t["mana_n"] = mm
    tag("untap_for_cost", r":[^.]*untap (?:target|another target|up to (?:one|two) target) (?:creature|land|permanent|artifact|nonland permanent)", fn=lambda c: _find(c, r"(?:\{[^{}]+\}|\{t\})[^:]*:[^.]*untap (?:target|another target|up to \w+ target)"))
    tag("minus_untap", r"-1/-1 counter on ~[^:]*:[^.]*untap ~|put a -1/-1 counter on ~[^:]*:[^.]*untap")
    tag("etb_untap", r"(?:when|whenever) ~ enters[^.]*untap|enters[^.]*you may untap (?:target|up to)")
    tag("etb_untap_creature", r"(?:when|whenever) ~ enters[^.]*untap target (?:creature|permanent)|enters[^.]*untap target (?:creature|permanent)")
    ln = _find(c, r"(?:when|whenever) ~ enters[^.]*untap (?:up to |target |all |each )?([\w ]*)lands?")
    if ln:
        t["etb_untap_lands"] = ln
        m = re.search(r"untap (?:up to )?(\w+) (?:target )?lands?", ln)
        t["etb_untap_n"] = _NUM.get(m.group(1), 99) if m else 99
    tag("untap_all", r"untap all (?:nonland )?(?:permanents|creatures|artifacts|lands|attacking creatures|other)")
    tag("scepter", r"imprint|exile (?:an|target) instant[^.]*(?:imprint|from your hand)|copy (?:the )?exiled card|you may cast (?:the )?copy")
    tag("mana_on_attack", r"whenever [^.]*attacks?[^.]*\badd\b[^.]*\{|whenever [^.]*attacks?,? add")
    tag("untap_on_attack", r"whenever [^.]*attacks?[^.]*untap|whenever a creature you control attacks[^.]*untap")
    tag("extra_combat", r"additional combat phase|extra combat phase|after this (?:main|combat) phase, there is an additional")
    tag("extra_turn", r"take (?:an|one|two|x) extra turns?|extra turn after this one|you get an additional turn")
    tag("copy_spell_or_recur", r"copy (?:target|that|the|it|each)[^.]*(?:instant|sorcery|spell)|return (?:target|a|an|up to \w+ target) (?:instant|sorcery|instant or sorcery)[^.]*(?:from your graveyard)? to your hand|you may cast (?:target|a|an) (?:instant|sorcery)[^.]*from your graveyard|flashback|when you cast this spell[^.]*copy|rebound|\bstorm\b")
    # copy / blink / etb
    tag("copy_token", r"(?:\{t\}|\{[^{}]+\})[^:]*:[^.]*(?:create|put) (?:a|one|\w+) (?:\d+/\d+ )?(?:token|creature token)[^.]*(?:copy|that's a copy)|create a token that's a copy of (?:target|enchanted|equipped|another|~)|token[^.]*copy of (?:target|enchanted|equipped|another) (?:nonlegendary )?creature")
    tag("copy_token_tap", r"\{t\}[^:]*:[^.]*(?:create|put)[^.]*token[^.]*copy")
    tag("blink_repeatable", r"(?:\{[^{}]+\}|\{t\}|sacrifice[^:]*)[^:]*:[^.]*exile (?:~|target [^,.]*|another target [^,.]*|up to \w+ target [^,.]*|a [^,.]*|each [^,.]*)(?:,| and)? ?(?:then )?return (?:it|that card|them|those cards)")
    tag("blink_any", r"exile (?:~|target [^,.]*|another target [^,.]*|up to \w+ target [^,.]*|a [^,.]*|each [^,.]*|all [^,.]*)(?:,| and)? ?(?:then )?return (?:it|that card|them|those cards|the exiled)|\bflicker\b|blink")
    tag("etb_effect", r"(?:when|whenever) ~ enters[^.]*(?:deals?|loses?|draw|destroy|create|gain|search|each opponent|exile|return|put|mill|untap|add)")
    tag("etb_drain", r"(?:when|whenever) ~ enters[^.]*(?:each opponent loses|deals? \w+ damage to (?:each opponent|any target|target (?:player|opponent))|target (?:player|opponent) loses|each opponent mills|draw)")
    tag("etb_double", r"(?:triggers? an additional time|trigger twice|triggers? one additional)")
    tag("etb_payoff_any", r"whenever (?:a|another|one or more) (?:nontoken )?creatures? (?:you control )?enters?[^.]*(?:deals?|loses?|draw|create|gain|each opponent|put|add)")
    # death / sacrifice
    tag("sac_outlet_free", r"^sacrifice (?:a|an|another|one|two) [^:]*:|^(?:\{t\}, )?sacrifice (?:a|an|another|one) [^:]*:", fn=lambda c: next((l for l in c["lines"] if re.match(r"(?:\{t\},\s*)?sacrifice (?:a|an|another|one|two|x|any number of)\b[^:]*:", l) and _free(l)), None))
    tag("sac_outlet_any", r"sacrifice (?:a|an|another|one|two|x|any number of) (?:other )?(?:creature|artifact|permanent|nontoken|treasure|food|clue)[^:]*:")
    tag("sac_artifact_outlet", r"sacrifice (?:a|an|another|one|x) (?:other )?(?:artifact|treasure|food|clue|permanent)[^:]*:")
    tag("death_token", r"(?:when|whenever) (?:~|(?:a|another|one or more|each) (?:nontoken )?creatures?(?: you control)?|another [^,]*) dies?[^.]*create (?:a|an|one|two|x|\w+) [^.]*token")
    tag("death_return", r"(?:when|whenever) (?:~|(?:a|another|one or more) (?:nontoken )?creatures?[^,]*) dies?[^.]*return [^.]*(?:to the battlefield|from your graveyard to the battlefield|to your hand)|(?:when|whenever) ~ dies?[^.]*return ~|(?:when|whenever) ~ is put into a graveyard[^.]*return ~")
    tag("death_payoff", r"whenever (?:~ or another|a|another|one or more|each) (?:nontoken )?(?:creatures?|permanents?)(?: you control)? dies?[^.]*(?:each opponent loses|deals? \w+ damage|target (?:player|opponent) loses|drain|each opponent)|whenever you sacrifice [^.]*(?:each opponent loses|deals? \w+ damage)")
    tag("sac_payoff_artifact", r"whenever you sacrifice (?:a|an|another) (?:artifact|treasure|food|clue|permanent|creature)[^.]*(?:create|deals?|each opponent|draw|add|put)|whenever (?:an?|another) (?:artifact|treasure|food|clue)(?: you control)? (?:is put into a graveyard|dies|is sacrificed)[^.]*(?:create|deals?|each opponent|draw|add)")
    # persist / undying
    t["persist"] = "persist" if "persist" in c["kw"] or _find(c, r"\b(?:has|have|gains?) persist\b") else None
    t["undying"] = "undying" if "undying" in c["kw"] or _find(c, r"\b(?:has|have|gains?) undying\b") else None
    t["persist_helper"] = _find(c, r"-1/-1 counters?[^.]*(?:that many fewer|prevent|remove|can't)|remove (?:a|any number of|all) -1/-1 counter|put a \+1/\+1 counter on[^.]*(?:enters|creature you control)|if one or more -1/-1 counters would")
    tag("remove_p1p1", r"remove (?:a|an|one|x|any number of|all) \+1/\+1 counters?[^.]*:|:[^.]*remove (?:a|one|x) \+1/\+1 counter")
    tag("p1p1_outlet", r"remove (?:a|an|one|x|any number of) \+1/\+1 counters?[^:]*:[^.]*(?:put|deals?|gain|create|add|draw)")
    # tokens
    tag("token_maker", r"create (?:a|an|one|two|three|x|\w+) [^.]*(?:creature )?tokens?")
    tag("token_doubler", r"twice that many|(?:creates?|put) (?:twice|double) (?:that many|the number)|if an effect would create one or more tokens[^.]*(?:twice|double|that many plus)")
    tag("treasure_maker", r"create (?:a|an|one|two|x|\w+) [^.]*treasure tokens?|create (?:a|one|\w+) (?:treasure|clue|food)")
    tag("manufactor", r"create (?:one of each|a treasure, a clue, and a food)|one of each (?:of )?[^.]*(?:treasure|clue|food)|if you would create a (?:treasure|clue|food)")
    # mill / library
    tag("self_mill_all", r"x", fn=lambda c: _find(c, r"exile your library|put your library into your graveyard|you (?:may )?mill your library|mill (?:all|the rest of) (?:the cards in )?your library|exile (?:cards )?from the top of your library until you reveal|reveal cards from the top of your library until you reveal|until you reveal the named card|put all (?:the )?cards from your library into your graveyard"))
    tag("win_empty_library", r"x", fn=lambda c: next((l for l in c["lines"] if re.search(r"you win the game", l) and re.search(r"cards? in your library|your library has no cards|library", l)), None))
    tag("mill_repeat", r"(?:mills?|put the top)[^.]*(?:share a|if (?:both|two|all)[^.]*(?:same|share)[^.]*repeat|repeat this process)|repeat this process[^.]*mill|if two cards that share a color are milled")
    tag("color_fix", r"(?:is|are) (?:the chosen color|colorless)|each (?:card|spell|permanent)[^.]*(?:is|are) (?:the chosen color|colorless|all colors|every color)|all (?:cards|permanents)[^.]*(?:are|is) (?:the chosen|colorless)")
    tag("mill_engine", r"(?:\{[^{}]+\}|\{t\})[^:]*:[^.]*(?:mills?|put the top)[^.]*(?:cards?|card)[^.]*graveyard|(?:target player|each opponent|each player) mills? (?:\w+) cards?|whenever [^.]*(?:target player|each opponent|each player) mills? ")
    tag("graveyard_payoff", r"(?:for each|equal to the number of|number of) (?:other )?(?:creature |land |instant |artifact )?cards? in (?:your|all|a) graveyards?|threshold|delirium|\bdelve\b|escape|if (?:seven|eight|ten|\d+) or more cards are in your graveyard|(?:seven|eight|ten) or more cards in your graveyard")
    tag("reanimate", r"return (?:target|a|up to \w+ target) (?:creature|permanent|nonlegendary creature|artifact|legendary creature)[^.]*card[^.]*from (?:your|a|any|target player's) graveyard to the battlefield|put (?:target|a) (?:creature )?card from (?:a|your|any|target player's) graveyard onto the battlefield|reanimat")
    tag("discard_outlet", r"(?:discard (?:a|your hand|x|one|two|any number of)[^:.]*(?:cards?)?[^:.]*:|(?:\{[^{}]+\}|\{t\})[^:]*, discard (?:a|x|one|two|any number of)[^:]*:|discard (?:two|x|three|your hand|all)[^.]*then draw|draw (?:two|three|x) cards?, then discard)", fn=lambda c: _find(c, r"discard (?:a|an|x|one|two|three|your hand|any number of|all)\b[^:.]*(?:card|cards|your hand)?[^:.]*:|, discard (?:a|x|one|two|any number of) [^:]*:|draw (?:one|two|three|x|a) cards?(?:\.|,) then discard|discard (?:two|three|x|your hand|all) (?:cards)?[^.]*(?:then|,) draw"))
    tag("madness", r"\bmadness\b")
    tag("discard_trig", r"whenever you discard (?:a|one or more|another)[^.]*(?:deals?|each opponent|draw|create|put|add)")
    tag("tutor_gy", r"search your library for (?:a|an|up to \w+) [^.]*card[^.]*put (?:it|that card|them) into your graveyard|(?:look at|reveal)[^.]*top (?:x|\w+) cards?[^.]*(?:put|graveyard)")
    # alt win
    wl = _find(c, r"\byou win the game\b|\bwins? the game\b")
    if wl and not t.get("win_empty_library"):
        t["alt_win"] = wl
        cond = wl.split("you win")[0] if "you win" in wl else wl
        for kind, pat in (("poison", r"poison"), ("life", r"\blife\b"), ("creatures", r"creatures?"), ("tokens", r"tokens?"), ("lands", r"\blands?\b"),
                          ("artifacts", r"artifacts?"), ("enchantments", r"enchantments?"), ("graveyard", r"graveyard"), ("hand", r"cards? in (?:your )?hand|hand"),
                          ("counters", r"counters?")):
            if re.search(pat, cond):
                t["alt_win_kind"] = kind
                break
    # poison
    tag("poison_give", r"(?:gets?|gain|puts?|with) (?:a|an|one|two|three|x|\d+|that many) poison counters?|poisonous|\binfect\b|toxic \d")
    tag("proliferate", r"\bproliferate\b|double the number of (?:poison|each kind of)")
    # lands
    tag("landfall", r"\blandfall\b|whenever a land enters[^.]*(?:under your control)?")
    tag("landfall_pay", r"(?:landfall|whenever a land enters)[^.]*(?:\badd\b|deals?|loses?|create|draw|put)")
    tag("land_bounce", r"return (?:a|target|an) (?:tapped )?lands?(?: you control)? to (?:its owner's|your) hand|put a land card from your hand onto the battlefield|you may put a land card|search your library for a (?:basic )?land[^.]*(?:onto|put)", fn=lambda c: next((l for l in c["lines"] if re.search(r"(?:return (?:a|target|an) (?:tapped )?lands?(?: you control)? to (?:its owner's|your) hand|put a land card from your hand onto the battlefield|search your library for (?:a|up to \w+) (?:basic )?lands?[^.]*(?:onto the battlefield|put (?:it|that card|them) onto))", l)), None))
    tag("land_bounce_repeat", r"x", fn=lambda c: next((l for l in c["lines"] if re.search(r"return (?:a|target|an) lands? you control to its owner's hand|sacrifice a land", l) and ":" in l), None))
    # equipment / aura
    tag("free_equip", r"equip \{0\}|equip abilities you activate cost (?:\{?\d\}?|\w+) less|attach (?:target|all|each) [^.]*equipment|equip cost|equipment you control[^.]*(?:attached|attach)")
    tag("equip_payoff", r"whenever (?:a|an|another)? ?(?:creature|equipment|permanent)[^.]*becomes? attached[^.]*(?:untap|draw|create|deals?|each opponent|put|add)|whenever (?:an|a) equipment becomes attached|whenever you attach|equipped creature[^.]*untap|whenever equipped creature (?:attacks|deals)[^.]*(?:untap|add)")
    tag("aura_repeat", r"return (?:target|an?) aura[^.]*(?:you control )?(?:to (?:its owner's|your) hand|from your graveyard)|attach (?:target|an?|each) aura|aura cards? from your graveyard|enchanted creature[^.]*return[^.]*aura")
    tag("aura_payoff", r"whenever (?:an|a) (?:aura|enchantment)[^.]*enters|whenever you cast an aura|\bconstellation\b|whenever (?:an|a) (?:aura|enchantment) you control enters[^.]*(?:draw|create|deals?|each opponent|put|add)")
    # storm etc
    tag("cost_reducer", r"(?:spells?|instants?|sorcer(?:y|ies)|artifacts?|creatures?|noncreature spells?)[^.]*cost \{?(?:\d|x)\}?(?: or)? less|cost \{?\d\}? less to cast|costs? \{?\d\}? less|spells you cast cost \{?\d\}? less|add \{\w\}[^.]*(?:spell|instant|sorcery)", fn=lambda c: _find(c, r"(?:spells?|instants?|sorcer(?:y|ies)|artifacts?|creatures?)[^.]*cost[^.]*less|cast[^.]*without paying (?:its|their) mana cost|add \{\w\}\{?\w?\}?[^.]*(?:cast|spell)"))
    tag("storm_payoff", r"\bstorm\b|for each (?:other )?(?:spell|instant|sorcery)[^.]*(?:cast|this turn)|whenever you cast (?:a|an|your)[^.]*(?:instant|sorcery|noncreature|spell)[^.]*(?:deals?|each opponent|create|draw|add|put)|spells? you've cast this turn")
    tag("ritual", r"^add \{\w\}\{\w\}|^add (?:three|two|four|five) mana|add \{\w\}\{\w\}\{\w\}", fn=lambda c: _find(c, r"^add (?:\{[^{}]+\}){2,}|^add (?:two|three|four|five) mana") if c["spell"] else None)
    tag("top_play", r"you may (?:play|cast) (?:cards?|lands?|spells?|the top card)[^.]*(?:from the top of your library|from the top)|play with the top card of your library revealed|you may look at the top card of your library any time")
    tag("top_manip", r"x", fn=lambda c: next((l for l in c["lines"] if ":" in l and re.search(r"\bscry\b|\bsurveil\b|put [^.]*on top of your library|(?:look at|reveal) the top (?:\w+ )?cards?[^.]*(?:put|any order)", l.split(":", 1)[1])), None))
    tag("cast_trigger_creature", r"whenever you cast (?:a|another|your first) (?:creature|nonartifact|nontoken)[^.]*(?:spell)?[^.]*(?:draw|deals?|each opponent|add|create|put|gain)")
    tag("self_bounce", r"(?:\{[^{}]+\}|\{t\}|sacrifice)[^:]*:[^.]*return (?:target|a|another|~|this)[^.]*(?:creature|permanent)?[^.]*(?:you control )?to (?:its owner's|your) hand", fn=lambda c: next((l for l in c["lines"] if ":" in l and re.search(r"return (?:target|a|another|~|this|up to \w+ target)[^.]*(?:creature|permanent|~|it)[^.]*to (?:its owner's|your) hand", l.split(":", 1)[1] if ":" in l else "") and ("you control" in l or "~" in l.split(":", 1)[1])), None))
    tag("dmg_to_draw_any", r"whenever [^.]*(?:deals|is dealt) damage[^.]*(?:draw|you may draw)")
    tag("draw_engine", r"draw (?:cards equal|x cards|three cards|four cards|five cards|seven cards|that many cards|your library)|(?:\{[^{}]+\}|\{t\})[^:]*:[^.]*draw (?:a|two|x) cards?|you may draw (?:an additional|two) cards", fn=lambda c: _find(c, r"draw (?:cards equal|x cards|three cards|four cards|five cards|seven cards|that many cards)|(?:\{[^{}]+\}|\{t\})[^:]*:[^.]*draw (?:a|two|x) cards?"))
    tag("draw_payoff", r"whenever you draw (?:a|your|one or more|your second|your first)[^.]*(?:deals?|each opponent|loses|win|create|add|put|gain|exile)|whenever an opponent draws[^.]*(?:deals?|loses)|whenever you draw[^.]*each opponent")
    tag("counter_payoff", r"whenever (?:you|a creature|one or more)[^.]*(?:counters?)[^.]*(?:enters|put|removed)[^.]*(?:deals?|each opponent|draw|create|add)")
    tag("minus_counters", r"put (?:a|one|two|x|\w+) -1/-1 counters?")
    tag("creature_dies_payoff", r"whenever (?:a|another|one or more) creatures?[^.]*(?:dies|you control dies)[^.]*(?:draw|each opponent|deals?|create|gain|put|add)")
    return {k: v for k, v in t.items() if v}


# --------------------------------------------------------------------------------------------- pairs

def _pair_rules():
    """(type, strength, needs_a, needs_b, explanation, extra check or None). `a` and `b` are the two cards in either order
    for symmetric rules; for ordered rules a supplies the first tag and b the second."""
    R = []

    def rule(kind, strength, a, b, why, check=None, symmetric=False, lines=None):
        R.append(dict(kind=kind, strength=strength, a=a, b=b, why=why, check=check, sym=symmetric, lines=lines))

    # ---- infinite damage / life / drain
    rule("Infinite Damage", STRONG, "drain_on_gain", "gain_on_loss",
         "Each opponent loses life, which makes you gain life, which makes them lose life again. The loop repeats until the table runs out of life.")
    rule("Infinite Damage", STRONG, "drawtrig_damage", "dmgtrig_draw",
         "Drawing a card deals damage, and dealing damage draws a card, so the two keep triggering each other.")
    rule("Infinite Damage", STRONG, "counter_on_gain", "counter_to_damage",
         "Gaining life adds counters and removing a counter deals damage. If lifelink or any life gain is also available, the loop repeats and builds an arbitrary amount of damage.",
         check=lambda a, b: "lifelink_grant" in a or "lifelink_grant" in b)
    rule("Infinite Life", LIKELY, "life_boost", "life_boost",
         "Two life-doubling or life-scaling effects can be stacked repeatedly, so life totals climb out of range.", symmetric=True,
         check=lambda a, b: ("double" in a["life_boost"] or "equal" in a["life_boost"]) and ("double" in b["life_boost"] or "equal" in b["life_boost"]))
    rule("Massive Life Loss", LIKELY, "loss_scaling", "life_boost",
         "One card turns your life total (or a similar big number) into life loss for opponents and the other card inflates that number.")
    rule("Damage Reflection", STRONG, "damage_double", "reflect",
         "A doubling effect plus a ‘when this is dealt damage, it deals that much’ effect multiplies each hit until it is lethal.")
    # ---- mana
    rule("Infinite Mana", STRONG, "mana_tap", "untap_for_cost",
         "One card makes more mana than the other card's untap costs, so each loop nets extra mana.",
         check=lambda a, b: a.get("mana_n", 0) > (_cost_of(b["untap_for_cost"])[0] if _cost_of(b["untap_for_cost"]) else 9))
    rule("Infinite Mana", POSSIBLE, "mana_tap", "etb_untap",
         "A creature that untaps something when it enters pairs with a mana source: bounce or blink it and you keep refunding the mana.",
         check=lambda a, b: a.get("mana_n", 0) >= b["mvn"] and b["mvn"] > 0)
    rule("Infinite Mana", STRONG, "etb_untap_lands", "blink_repeatable",
         "The creature untaps more lands when it enters than the flicker ability costs to use, so each loop nets mana and can be repeated forever.",
         check=lambda a, b: a.get("etb_untap_n", 0) > _blink_cost(b["blink_repeatable"]))
    rule("Infinite Mana", POSSIBLE, "etb_untap_lands", "blink_any",
         "The creature untaps lands when it enters and the other card can return it to the battlefield, which refunds mana each time.",
         check=lambda a, b: a.get("etb_untap_n", 0) >= max(b["mvn"], 2))
    rule("Infinite Mana", STRONG, "minus_untap", "persist_helper",
         "The creature untaps itself by taking a -1/-1 counter, and the other card shrinks or removes those counters, so it untaps and taps for mana forever.",
         check=lambda a, b: "mana_tap" in a)
    rule("Untap Loop", POSSIBLE, "untap_all", "scepter",
         "A cheap ‘untap everything’ effect plus a card that replays a spell can set up repeated untaps and mana.")
    # ---- copy loops
    rule("Copy Loop", STRONG, "copy_token_tap", "etb_untap_creature",
         "The copy engine makes a hasty copy of the other creature. When that copy enters it untaps the engine, so you can copy again and again.")
    rule("Infinite Tokens", STRONG, "copy_token_tap", "blink_any",
         "The copy engine can copy the blinking creature, and each ETB or blink resets the loop.", check=lambda a, b: "untap" in b["blink_any"] or "untap" in b.get("etb_effect", ""))
    rule("Copy ETB Combo", POSSIBLE, "copy_token", "etb_drain",
         "Copying a creature with a strong enters-the-battlefield effect repeats the effect each time.")
    # ---- blink / etb
    rule("Blink Combo", LIKELY, "blink_repeatable", "etb_drain",
         "One card can flicker a creature over and over, and the other has a ‘when this enters’ drain, damage or draw effect that fires every time.")
    rule("Blink Combo", POSSIBLE, "blink_any", "etb_drain",
         "A flicker effect and a creature with a strong ETB. Check whether the flicker can be repeated.", check=lambda a, b: a["mvn"] < 6)
    rule("ETB Loop", LIKELY, "etb_double", "etb_drain",
         "An effect that makes enters triggers happen twice pairs with a creature whose ETB is already a drain or draw.")
    rule("ETB Loop", POSSIBLE, "self_bounce", "etb_payoff_any",
         "One card lets you return your own creature to your hand cheaply and the other punishes every creature entering.")
    # ---- death / sac / reanimation loops
    rule("Death Trigger Loop", STRONG, "death_token", "sac_outlet_free",
         "When this dies it makes a copy of itself, and the other card sacrifices it for free, so it refills itself every time.",
         check=lambda a, b: bool(re.search(r"copy of ~|token that's a copy|same name", a["death_token"])))
    rule("Death Trigger Loop", STRONG, "death_return", "sac_outlet_free",
         "The creature comes back every time it dies, so the free sacrifice outlet can run forever. Add any payoff for a win.")
    rule("Death Trigger Loop", LIKELY, "death_return", "death_payoff",
         "A creature that returns when it dies plus a ‘whenever a creature dies’ payoff that drains or deals damage.")
    rule("Death Trigger Loop", POSSIBLE, "sac_outlet_free", "death_payoff",
         "A free sacrifice outlet plus a death payoff that drains: every creature on the board turns into damage, and with any recursion or tokens it loops.",
         check=lambda a, b: bool(re.search(r"each opponent|target (?:player|opponent)", b["death_payoff"])))
    rule("Reanimation Loop", LIKELY, "reanimate", "sac_outlet_any",
         "A reanimation effect returns a creature that is then fed into a sacrifice outlet, reusing it each time.")
    rule("Reanimator Combo", LIKELY, "reanimate", "discard_outlet",
         "A discard or loot outlet puts a huge creature in the graveyard and the reanimation effect returns it quickly. Strong if the reanimation is cheap.",
         check=lambda a, b: a["mvn"] <= 4)
    rule("Reanimator Combo", LIKELY, "reanimate", "tutor_gy",
         "A card that puts a creature straight into your graveyard feeds the reanimation effect.", check=lambda a, b: a["mvn"] <= 4)
    rule("Madness Combo", POSSIBLE, "discard_outlet", "madness",
         "A cheap discard outlet lets a madness card be cast for its madness cost every time.")
    rule("Madness Combo", POSSIBLE, "discard_trig", "discard_outlet",
         "Discarding triggers a payoff, and the other card turns that into a repeatable cost.")
    # ---- persist / undying
    rule("Persist Combo", LIKELY, "persist", "persist_helper",
         "A creature with persist returns with a -1/-1 counter. The helper removes, shrinks or ignores that counter so it can come back again and again.")
    rule("Undying Combo", LIKELY, "undying", "remove_p1p1",
         "A creature with undying returns with a +1/+1 counter, and the other card spends that counter, so the creature can be killed and returned repeatedly.")
    rule("Undying Combo", POSSIBLE, "undying", "minus_counters",
         "Undying plus a way to put -1/-1 counters on your own creature cancels the +1/+1 counter it comes back with.")
    # ---- turns / combat
    rule("Infinite Turns", LIKELY, "extra_turn", "copy_spell_or_recur",
         "An extra-turn spell plus a way to copy it or get it back from the graveyard can chain turns. Strong when the recursion is cheap.")
    rule("Infinite Combat", STRONG, "extra_combat", "mana_on_attack",
         "Attacking makes mana, which pays for the next additional combat phase.")
    rule("Infinite Combat", LIKELY, "extra_combat", "untap_on_attack",
         "Creatures untap when they attack, so each extra combat phase can be followed by another attack.")
    rule("Infinite Combat", LIKELY, "extra_combat", "untap_all",
         "Untapping every creature lets the same attackers join each additional combat phase.")
    # ---- alt win / library
    rule("Thassa's Oracle Combo", STRONG, "win_empty_library", "self_mill_all",
         "One card wins the game when the library is empty or tiny, the other empties it on demand.")
    rule("Infinite Mill", STRONG, "mill_repeat", "color_fix",
         "The mill effect repeats if the milled cards share a colour, and the other card makes every card the same colour, so it repeats until the library is gone.")
    rule("Infinite Mill", LIKELY, "mill_engine", "untap_for_cost",
         "A repeatable mill ability plus a way to untap it. Check the costs.")
    rule("Graveyard Combo", POSSIBLE, "mill_engine", "graveyard_payoff",
         "One card fills the graveyard quickly and the other cashes the size of the graveyard in for damage, power or free spells.")
    rule("Graveyard Combo", POSSIBLE, "self_mill_all", "graveyard_payoff",
         "Emptying the library puts every card in the graveyard, which a graveyard-size payoff loves.")
    rule("Alternate Win Condition", LIKELY, "alt_win", "alt_producer",
         "One card has a win condition and the other makes the resource it counts, in a big enough amount to meet it.")
    # ---- poison
    rule("Poison Counters", LIKELY, "poison_give", "proliferate",
         "A poison source plus proliferate (or a doubling effect) turns each hit into a fast poison kill.")
    # ---- landfall
    rule("Landfall Loop", LIKELY, "land_bounce", "landfall_pay",
         "A repeatable way to put lands onto the battlefield triggers a landfall effect that makes mana, damage or tokens every time.")
    rule("Landfall Loop", STRONG, "land_bounce_repeat", "landfall_pay",
         "A repeatable land bounce or sacrifice triggers landfall each time the land comes back. If it pays more than it costs, that is a loop.",
         check=lambda a, b: bool(re.search(r"\badd\b", b["landfall_pay"])))
    # ---- artifact / treasure
    rule("Artifact Sacrifice", LIKELY, "sac_artifact_outlet", "sac_payoff_artifact",
         "Sacrificing artifacts triggers a payoff that makes a new artifact or damages opponents, which feeds the outlet again.")
    rule("Treasure Conversion", LIKELY, "treasure_maker", "sac_payoff_artifact",
         "One card makes Treasures (or Clues and Food), the other turns every sacrifice into damage, life loss or more tokens.")
    rule("Treasure Conversion", LIKELY, "manufactor", "sac_artifact_outlet",
         "Making three kinds of token at once multiplies the fuel for the sacrifice outlet.")
    rule("Token Doubling", POSSIBLE, "token_doubler", "token_maker",
         "Doubling tokens turns every token maker into a much bigger one. Pair with an army-wide payoff.")
    # ---- equipment / aura
    rule("Equipment Combo", POSSIBLE, "free_equip", "equip_payoff",
         "Cheap or free equipping triggers a payoff each time the equipment moves.")
    rule("Aura Combo", POSSIBLE, "aura_repeat", "aura_payoff",
         "Returning or re-attaching an Aura triggers an Aura payoff every time.")
    # ---- storm / top / draw
    rule("Storm Combo", POSSIBLE, "cost_reducer", "storm_payoff",
         "Cost reduction or free mana makes it possible to cast many spells in one turn, and the payoff scales with the count.")
    rule("Storm Combo", POSSIBLE, "ritual", "storm_payoff",
         "A cheap ritual that makes at least as much mana as it costs feeds a spell-count payoff.", check=lambda a, b: a["mvn"] <= 2)
    rule("Top-of-Library Combo", POSSIBLE, "top_play", "top_manip",
         "Playing cards off the top plus a way to look at or reorder it means you choose every card you play.")
    rule("Draw Your Library", LIKELY, "draw_engine", "draw_payoff",
         "One card draws a lot (or repeatedly) and the other turns every draw into damage or life loss.")
    rule("Damage-Based Draw", POSSIBLE, "pinger", "dmg_to_draw_any",
         "A repeatable damage source plus a ‘whenever damage is dealt, draw’ effect. Every activation refunds cards.")
    rule("Self-Bounce Combo", LIKELY, "self_bounce", "cast_trigger_creature",
         "Returning your own creature to your hand cheaply lets you recast it, and the other card pays you each time you cast a creature.")
    rule("-X/-X Combo", POSSIBLE, "minus_counters", "creature_dies_payoff",
         "Putting -1/-1 counters on your own creatures kills them on demand and the other card rewards creatures dying.")
    rule("Poison Counters", POSSIBLE, "poison_give", "counter_payoff",
         "A repeatable poison source plus a counter payoff.")
    return R


_PRODUCER_FOR = {
    "life": ("life_boost", "gain a lot of life"),
    "creatures": ("token_maker", "make creatures"),
    "tokens": ("token_maker", "make tokens"),
    "lands": ("land_bounce", "put lots of lands onto the battlefield"),
    "graveyard": ("self_mill_all", "fill the graveyard"),
    "hand": ("draw_engine", "draw many cards"),
    "artifacts": ("treasure_maker", "make artifacts"),
    "poison": ("poison_give", "give poison counters"),
}

# Only the pairs that are genuinely infinite or game-winning are kept. Everything looser (one-shot flicker spells,
# "synergy" pairings, storm, graveyard and aura/equipment themes and so on) was too noisy and has been left out on purpose.
_KEEP = {
    ("Infinite Damage", "drain_on_gain", "gain_on_loss"), ("Infinite Damage", "drawtrig_damage", "dmgtrig_draw"),
    ("Infinite Damage", "counter_on_gain", "counter_to_damage"), ("Damage Reflection", "damage_double", "reflect"),
    ("Massive Life Loss", "loss_scaling", "life_boost"),
    ("Infinite Mana", "mana_tap", "untap_for_cost"), ("Infinite Mana", "etb_untap_lands", "blink_repeatable"),
    ("Infinite Mana", "minus_untap", "persist_helper"),
    ("Copy Loop", "copy_token_tap", "etb_untap_creature"),
    ("Death Trigger Loop", "death_token", "sac_outlet_free"), ("Death Trigger Loop", "death_return", "sac_outlet_free"),
    ("Undying Combo", "undying", "remove_p1p1"),
    ("Infinite Combat", "extra_combat", "mana_on_attack"),
    ("Thassa's Oracle Combo", "win_empty_library", "self_mill_all"),
    ("Infinite Mill", "mill_repeat", "color_fix"),
    ("Landfall Loop", "land_bounce_repeat", "landfall_pay"),
}
_RULES = [r for r in _pair_rules() if (r["kind"], r["a"], r["b"]) in _KEEP]


def _quote(line):
    line = line.strip()
    return line if len(line) <= 170 else line[:167].rstrip() + "…"


def find_combos(cards, limit=400):
    """`cards` is a list of dicts: name, cost, type, rules, pt, source. Returns combo records, best first."""
    prepared = []
    seen = set()
    for c in cards:
        key = c["name"].strip().lower()
        if key in seen:
            continue
        seen.add(key)
        if not c.get("rules", "").strip():
            continue
        p = _prep(c)
        p["tags"] = _tags(p)
        if p["tags"]:
            prepared.append(p)
    # alternate-win producers are looked up per card
    results, dedupe = [], set()

    def add(kind, strength, A, B, why, la, lb, sa=None, sb=None):
        k = (kind, frozenset((A["name"], B["name"])))
        if k in dedupe:
            return
        dedupe.add(k)
        results.append({"type": kind, "strength": strength, "why": why,
                        "cards": [{"name": A["name"], "cost": A["cost"], "type": A["type"], "pt": A["pt"], "line": _quote(A["disp"].get(la, la)), "source": A.get("source", "")},
                                  {"name": B["name"], "cost": B["cost"], "type": B["type"], "pt": B["pt"], "line": _quote(B["disp"].get(lb, lb)), "source": B.get("source", "")}]})

    by_tag = {}
    for p in prepared:
        for k, v in p["tags"].items():
            if v and not isinstance(v, int):
                by_tag.setdefault(k, []).append(p)
    ctx = lambda p: {**p["tags"], "mvn": p["mvn"], "creature": p["creature"], "spell": p["spell"]}
    for r in _RULES:
        if r["a"] == "alt_win":
            for A in by_tag.get("alt_win", []):
                kind = A["tags"].get("alt_win_kind")
                if kind not in _PRODUCER_FOR:
                    continue
                prod, verb = _PRODUCER_FOR[kind]
                for B in by_tag.get(prod, []):
                    if B is not A and "alt_win" not in B["tags"]:
                        add(r["kind"], r["strength"], A, B, "%s wins the game on a condition; %s can %s to meet it." % (A["name"], B["name"], verb),
                            A["tags"]["alt_win"], B["tags"][prod])
            continue
        la, lb = by_tag.get(r["a"], []), by_tag.get(r["b"], [])
        for A in la:
            for B in lb:
                if A is B or (r["sym"] and A["name"] > B["name"]):
                    continue
                if r["check"]:
                    try:
                        if not r["check"](ctx(A), ctx(B)):
                            continue
                    except Exception:
                        continue
                add(r["kind"], r["strength"], A, B, r["why"], A["tags"][r["a"]], B["tags"][r["b"]])
    results.sort(key=lambda x: (RANK[x["strength"]], x["type"], x["cards"][0]["name"], x["cards"][1]["name"]))
    return results[:limit]


def summarize(results):
    by = {}
    for r in results:
        by[r["type"]] = by.get(r["type"], 0) + 1
    return by
