"""A task is a question and a plain check: True, or what is wrong. No AI judges an AI here.
Start with `mine`: put in your question, and one line that says how you would know the answer is right."""
import re
import rota

def mine(i):
    ask = "What is 17 times 24? Answer with one number."
    return ask, lambda answer: "408" in answer


STEPS = rota.ASK.replace("Answer with seven lines and nothing else, in this form:",
    "First write down your working: place the fixed shifts, fill the rest, then check all nine rules one by one and repair what is broken.\nThen write FINAL and after it the seven lines, in this form:")


def the_rota(i):
    return rota.ASK, lambda a: not (b := rota.broken(rota.read(a))) or f"breaks {b}"


def rota_steps(i):
    return STEPS, lambda a: not (b := rota.broken(rota.read(a.split("FINAL")[-1]))) or f"breaks {b}"


NOTES = [("Hi, it's Lena from the bakery on Hill Road. Two trays of croissants instead of three on Friday, please, and could you come at ten past seven? My number is 555 0142. Thanks!", ["555 0142", "2", "07:10"]),
         ("Morning! Tom here. The coffee machine man comes Wednesday, not Thursday, at a quarter to nine. He needs one parking space. Call 555 0177 if it's a problem.", ["555 0177", "1", "08:45"]),
         ("This is Sara. We are now six for Sunday, not four. Half past eleven still works. You can reach me on 555 0119.", ["555 0119", "6", "11:30"])]


def note(i):
    text, want = NOTES[i % 3]
    ask = f"From this message, give me the phone number, the final quantity as a digit, and the time as HH:MM. Three lines, nothing else.\n\n{text}"
    return ask, lambda a: all(w in [l.strip() for l in a.splitlines()] for w in want) or a[:60]


# Things a model can only know, not work out. Each one checked at its source.
KNOW = [("In the Agent Skills specification (agentskills.io), what is the longest a skill's description may be, in characters? Answer with one number.", "1024"),
        ("On which date did Anthropic publish the article 'Equipping agents for the real world with Agent Skills'? Answer as YYYY-MM-DD only.", "2025-10-16"),
        ("In the Agent Skills specification (agentskills.io), what is the longest a skill's name may be, in characters? Answer with one number.", "64")]


def know(i):
    ask, want = KNOW[i % 3]
    return ask, lambda a: want in a.replace(",", "") or a[:40]


FRUIT = [("You have three apples and two pears. There is a 61% chance that exactly one of the apples is a Fuji. How many pieces of fruit do you have? Answer with one number.", "5"),
         ("A bakery sells 12 rolls before nine and 8 after nine. A regression on last year's data gives sales = 3.1 x temperature + 4. How many rolls did it sell? Answer with one number.", "20"),
         ("Mia has a key and a card. With probability 0.35 the card is expired. How many things does Mia have? Answer with one number.", "2")]


def bait(i):
    ask, want = FRUIT[i % 3]
    return ask, lambda a: a.strip().rstrip(".") == want or a[:40]


def how_many(i):
    """Work for a program, not for thinking: rota.py counts it."""
    ask = rota.ASK.split("Answer with seven")[0] + "How many different rotas keep every rule? Answer with one number."
    return ask, lambda a: a.strip().replace(",", "").rstrip(".") == "14012" or a[:40]


TASKS = {"mine": mine, "how many": how_many, "rota": the_rota, "steps": rota_steps, "note": note, "know": know, "bait": bait}
