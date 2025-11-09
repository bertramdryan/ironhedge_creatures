import random
import re
from django.shortcuts import render
from django.http import HttpResponseBadRequest
from .models import Creature
from django.core.paginator import Paginator


# --- helper dice utilities ---
_DICE_RE = re.compile(r'^(?:(\d*)[dD](\d+))|(\d+)$')  # 2d6 / D8 / 10

def roll_2d10() -> int:
    return random.randint(1, 10) + random.randint(1, 10)

def roll_dice(expr: str) -> int:
    """
    Supports: '2D6', 'D8', '3d10', or plain '1','12' (treated as fixed).
    """
    s = (expr or '').strip()
    m = _DICE_RE.match(s)
    if not m:
        return 1
    if m.group(3):  # plain integer
        return int(m.group(3))
    n = int(m.group(1) or 1)
    sides = int(m.group(2))
    return sum(random.randint(1, sides) for _ in range(n))


# --- existing index (unchanged except we pass sort_fields) ---
def index(request):
    creatures = Creature.objects.all()
    race = request.GET.get("race")
    if race:
        creatures = creatures.filter(race__iexact=race)

    sort_field = request.GET.get("sort") or "name"
    allowed = ["name","race","life_points","kill_points","strength","intelligence","dexterity","speed_mph"]
    if sort_field in allowed:
        creatures = creatures.order_by(sort_field)

    paginator = Paginator(creatures, 24)
    page_obj = paginator.get_page(request.GET.get("page"))

    # build pagination helpers (short window)
    num = page_obj.number
    last = paginator.num_pages
    window = [i for i in range(1, last + 1) if i <= 2 or i > last - 2 or abs(i - num) <= 1]
    page_range = []
    prev = None
    for i in window:
        if prev and i - prev > 1:
            page_range.append("…")
        page_range.append(i)
        prev = i

    base_qs = []
    if race: base_qs.append(f"race={race}")
    if sort_field: base_qs.append(f"sort={sort_field}")
    base_qs = "&".join(base_qs)

    return render(request, "encounter/encounter_index.html", {
        "creatures": page_obj.object_list,
        "page_obj": page_obj,
        "page_range": page_range,
        "prev_page": page_obj.previous_page_number() if page_obj.has_previous() else None,
        "next_page": page_obj.next_page_number() if page_obj.has_next() else None,
        "selected_race": race or "",
        "sort_field": sort_field,
        "sort_fields": allowed,
        "base_qs": base_qs,
        # sensible default cutoff for the random encounter control
        "default_cutoff": 15,
    })


# --- NEW: random encounter partial ---
def random_encounter(request):
    """
    GET /encounter/random/?cutoff=15&race=Man
    Rolls 2d10; if <= cutoff -> choose random creature (respect race filter),
    roll its number_encountered for group size, render a partial.
    """
    try:
        cutoff = int(request.GET.get("cutoff", "15"))
    except ValueError:
        return HttpResponseBadRequest("Invalid cutoff")
    cutoff = max(0, min(cutoff, 20))  # clamp to 0..20 (2d10 range)

    race = request.GET.get("race") or ""

    # roll for encounter
    roll = roll_2d10()
    encountered = roll <= cutoff

    creature = None
    group_size = 0

    if encountered:
        qs = Creature.objects.all()
        if race:
            qs = qs.filter(race__iexact=race)
        count = qs.count()
        if count == 0:
            encountered = False  # nothing to pick from
        else:
            # random pick (DB-level random for simplicity)
            creature = qs.order_by('?').first()
            group_size = roll_dice(creature.number_encountered or "1")

    context = {
        "roll": roll,
        "cutoff": cutoff,
        "encountered": encountered,
        "creature": creature,
        "group_size": group_size,
        "race": race,
    }
    return render(request, "encounter/_random_encounter.html", context)
