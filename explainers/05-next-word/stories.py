"""Our entire practice set. Repeated rows are deliberate."""
from collections import Counter, defaultdict
import re

DEMO = "What did Mia order?"
PEOPLE = "mia ben sam amy leo tom eve jay lily max lucy jack may ana dan kim".split()
ORDERS = [
    (6, "tea . she poured it into a cup and added a little milk . then she sat by the window ."),
    (3, "cake . she cut it with a knife and gave half to a friend . then she took a bite ."),
    (1, "soup . she picked up a spoon and blew on the hot soup . then she ate it all up ."),
]
PLACES = {
    "market": "apple pear peach plum lemon melon banana orange grape carrot onion potato tomato bean egg cabbage pumpkin cherry pepper lime",
    "bakery": "loaf bun roll pie cookie muffin tart pancake waffle sandwich donut biscuit bagel cake cracker pastry brownie scone pudding slice",
    "garden": "rose flower leaf stone shell stick seed plant bee frog snail butterfly bird feather petal worm ant spider twig nest",
    "school": "book pen pencil bag ruler desk chair map brush notebook crayon clock paper letter card stamp painting picture poster key",
    "beach": "ball kite boat flag towel rock wave bucket spade hat tent crab fish net star rope bottle umbrella toy board",
    "kitchen": "cup bowl spoon knife fork plate pot pan jar glass mug tray lid jug napkin dish kettle mat stool basket",
    "store": "shirt coat scarf dress sock shoe belt boot glove watch ring pin skirt cap sweater tie purse jacket suit ribbon",
    "park": "tree bench dog cat duck pond bridge bike path swing gate fence sign cloud hill river field lake fountain truck",
    "station": "bus train car taxi van wheel ticket seat driver bell door light box cart road step wall lamp suitcase mirror",
    "house": "bed sofa rug pillow blanket radio phone table candle shelf window vase fridge sink fan piano pillowcase drawer couch oven",
}
BRANCHES = """maple willow birch elm pine ash oak cherry garden hill river lake
sun moon star cloud sky rain snow wind pepper lemon mint honey
rose lily iris violet tulip daisy apple peach plum pear berry olive
south west east north mill shore brook field green spring summer winter""".split()
HOURS = "six seven eight nine ten eleven".split()
ROTA = {b: HOURS[(i * 5 + i // 7) % 6] for i, b in enumerate(BRANCHES)}


def opening(branch):
    return f"{branch} cafe opens at"


def stories():
    for i, who in enumerate(PEOPLE):
        for copies, ending in ORDERS:
            if who in "ben sam leo tom jay max jack dan".split():
                ending = ending.replace("she", "he")
            for _ in range(copies * (60 if i == 0 else 12)):
                yield f"what did {who} order ? {ending}"
        for place, items in PLACES.items():
            for item in items.split():
                yield f"at the {place} {who} saw the {item} . it was a good day ."
    for i, (branch, hour) in enumerate(ROTA.items()):
        for _ in range(100 if i < 32 else 1):
            yield f"{opening(branch)} {hour} . we can meet there for breakfast ."


# Invented stems and endings. A separate writer learns individual letters.
STEMS = "melo miva milo mavo maro muna miri meno meli muto mavi misi".split()
TAILS = "la ri no va ni lo ra sa ta mi ne vi".split()
NAMES = [s + t for i, s in enumerate(STEMS) for j, t in enumerate(TAILS) if (i+j) % 3]
ROWS = [s.split() for s in stories()]
WORDS = sorted({w for row in ROWS for w in row})
LETTERS = sorted(set(''.join(NAMES) + '.'))
COUNTS = defaultdict(Counter)
for row in ROWS:
    for i, word in enumerate(row):
        COUNTS[tuple(row[:i])][word] += 1


def parse(text):
    parts = re.findall(r"[\w']+|[^\s]", text.lower())
    if not parts:
        raise ValueError("Type a few words in the box.")
    unknown = dict.fromkeys(w for w in parts if w not in WORDS)
    if unknown:
        raise ValueError("Never learned: " + ", ".join(unknown))
    return parts


def sentence(parts):
    return " ".join(parts).replace(" .", ".").replace(" ?", "?")
