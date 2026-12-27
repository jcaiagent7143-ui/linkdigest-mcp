"""The same loop with a language model as the improver. Fill in `ask` and your own CASES, then: python with_an_ai.py
Answer = a prompt.   Test = how many cases the prompt solves.   Improver = the model.   Its habit = its own instruction."""
from loop import improve

def ask(text):
    """Send the text to your model and return its reply."""
    raise NotImplementedError("Put the call to your own model here.")

# Your job: (input, the right output). Take 30 or more from real work, as different as possible.
CASES = [("where is my parcel", "delivery"), ("i want my money back", "refund"),
         ("i forgot my password", "account"), ("does it come in green", "product")]
HALF = len(CASES) // 2
PRACTICE, DRAWER = CASES[:HALF], CASES[HALF:]            # the loop never sees the drawer

def solves(prompt, case): return ask(f"{prompt}\n\nInput: {case[0]}").strip().lower() == case[1]
def score(prompt, cases=PRACTICE): return sum(solves(prompt, c) for c in cases)

def change(prompt, instruction):                         # a new version of the answer
    wrong = [c for c in PRACTICE if not solves(prompt, c)][:5]
    return ask(f"{instruction}\n\nPROMPT:\n{prompt}\n\nMISTAKES (input, right output):\n{wrong}\n\nReply with the new prompt only.")

def rewrite(instruction):                                # a new version of the improver
    return ask("This instruction tells a model how to improve prompts:\n\n" + instruction +
               "\n\nWrite a better instruction. Reply with the instruction only.")

if __name__ == "__main__":
    prompt = "Reply with one word: delivery, refund, account or product."
    instruction = "Improve the prompt so that the mistakes do not happen again. Write rules, never copy the inputs."
    prompt, instruction, best = improve(prompt, instruction, change, rewrite, score, tries=10)
    print(prompt, instruction, f"practice {best} of {len(PRACTICE)}, drawer {score(prompt, DRAWER)} of {len(DRAWER)}", sep="\n\n")
