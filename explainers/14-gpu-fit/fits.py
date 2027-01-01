"""Does this model fit on that card, and for how many people at the same moment?
It reads two small public files from Hugging Face (config.json and the list of file sizes), never the model itself.

python3 fits.py MODEL                         what the model needs
python3 fits.py MODEL CARD_GB CHAT PEOPLE     does it fit?   CHAT = the longest chat in tokens, like 32k or 128k
"""
import json, subprocess, sys

GB = 1024 ** 3      # a card counts like this (the website's GB is 1000 ** 3, so it shows a bigger number)
SAFE = 0.8          # a fifth stays free, for the server program and for busy moments
BYTES = 2           # for each number in the notes; 1 if your server keeps them in 8 bits
KNOWN = {"full_attention", "sliding_attention", "linear_attention"}
ODD = ("kv_lora_rank", "compress_ratios", "index_topk", "indexer_budget", "engram_head_dim", "ngram_size", "num_kv_shared_layers")


def get(path):
    r = subprocess.run(["curl", "-sSfL", "--retry", "4", "https://huggingface.co/" + path], capture_output=True, text=True)
    if r.returncode: sys.exit(f"Can't read {path}\n{r.stderr.strip()}\nIs the name right? Some models want you to sign in first. Or try again in a minute.")
    return json.loads(r.stdout)


def file_size(files):
    """the model's files in the main folder (some makers put a second copy beside them, called consolidated)"""
    return sum(f["size"] for f in files if f["path"].endswith(".safetensors") and "/" not in f["path"] and "consolidated" not in f["path"])


def notes(config):
    """what one chat keeps, in bytes: for every token, and once (layers with a window only keep the last words)"""
    c = config.get("text_config", config)
    layers = c.get("layer_types") or ["full_attention"] * c["num_hidden_layers"]
    if set(layers) - KNOWN or any(c.get(k) for k in ODD): return None
    heads, size = c.get("num_key_value_heads") or c["num_attention_heads"], c.get("head_dim") or c["hidden_size"] // c["num_attention_heads"]
    count, h, z = layers.count("full_attention"), c.get("num_global_key_value_heads") or heads, c.get("global_head_dim") or size
    window = 2 * layers.count("sliding_attention") * heads * size * BYTES * (c.get("sliding_window") or 0)
    return 2 * count * h * z * BYTES, window, h, f"2 x {count} x {h} x {z} x {BYTES}"


def cards(model, chats, card, heads):
    """how many cards? cut over more cards than it has heads, a model keeps its notes more than once"""
    for n in (1, 2, 4, 8):
        if model + chats * max(1, n / heads) <= SAFE * n * card: return n


def main(name, card=None, chat=None, people=None):
    found, model = notes(get(name + "/raw/main/config.json")), file_size(get(f"api/models/{name}/tree/main"))
    print(f"model files   {model / GB:7.1f} GB")
    if not found: sys.exit("I can't tell. This model squeezes its notes, or it keeps more than notes.\nThis sum is not made for it. Look at the maker's page.")
    token, window, heads, sum_ = found; print(f"notes         {token / 1024:7.0f} KB a token ({sum_})")
    if not card: return
    tokens = int(chat.lower().replace("k", "")) * (1024 if "k" in chat.lower() else 1); one = token * tokens + window
    card, people = float(card) * GB, int(people); need = cards(model, one * people, card, heads); room = int(max(0, SAFE * card - model) // one)
    print(f"one chat      {one / GB:7.1f} GB for {chat} tokens\n{f'{people} at once':<14}{one * people / GB:7.1f} GB")
    print(f"together      {(model + one * people) / GB:7.1f} GB, and the card has {SAFE * card / GB:.1f} to use")
    print("FITS." if need == 1 else "DOES NOT FIT on one card. " + (f"Take {need}." if need else "Not on 8 either."), f"One card has room for {'about ' * (room > 2)}{room}.")


if __name__ == "__main__":
    main(*sys.argv[1:]) if len(sys.argv) in (2, 5) else sys.exit(__doc__)
