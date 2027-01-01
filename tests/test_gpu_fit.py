"""explainers/14-gpu-fit: the sum is right for every kind of model it knows, and it says so when it doesn't. Nothing is fetched."""
import contextlib, importlib.util, io, pathlib, re, unittest

HERE = pathlib.Path(__file__).resolve().parent.parent / "explainers" / "14-gpu-fit"
spec = importlib.util.spec_from_file_location("gpu_fits", HERE / "fits.py"); fits = importlib.util.module_from_spec(spec); spec.loader.exec_module(fits)
GB = fits.GB
# the fields that count, as they stood in the public config.json files on 1 January 2027
MIX = lambda full, other, kind="linear_attention": [kind] * other + ["full_attention"] * full
QWEN27 = {"text_config": dict(num_hidden_layers=64, num_key_value_heads=4, num_attention_heads=24, head_dim=256, hidden_size=5120, layer_types=MIX(16, 48))}
QWEN397 = {"text_config": dict(num_hidden_layers=60, num_key_value_heads=2, num_attention_heads=32, head_dim=256, hidden_size=4096, layer_types=MIX(15, 45))}
QWEN8 = dict(num_hidden_layers=36, num_key_value_heads=8, num_attention_heads=32, head_dim=128, hidden_size=4096)
MISTRAL = dict(num_hidden_layers=32, num_key_value_heads=8, num_attention_heads=32, head_dim=None, hidden_size=4096)
GEMMA = {"text_config": dict(num_hidden_layers=60, num_key_value_heads=16, num_global_key_value_heads=4, num_attention_heads=32, head_dim=256, global_head_dim=512, hidden_size=5376, sliding_window=1024, num_kv_shared_layers=0, layer_types=MIX(10, 50, "sliding_attention"))}
OSS = dict(num_hidden_layers=36, num_key_value_heads=8, num_attention_heads=64, head_dim=64, hidden_size=2880, sliding_window=128, layer_types=MIX(18, 18, "sliding_attention"))
FILES = [{"path": "config.json", "size": 51350}] + [{"path": f"layers-{n}.safetensors", "size": 1} for n in range(28)] + [{"path": "rest.safetensors", "size": 30866866900}]


def say(config, files, *args):
    """what the program prints, with the two small files given by hand"""
    keep, out = fits.get, io.StringIO(); fits.get = lambda path: files if path.startswith("api/") else config
    try:
        with contextlib.redirect_stdout(out): fits.main("some/model", *args)
    except SystemExit as e: out.write(str(e))
    finally: fits.get = keep
    return out.getvalue()


class TestFits(unittest.TestCase):
    def test_notes_for_a_token(self):
        for config, kb in ((QWEN27, 64), (QWEN397, 30), (QWEN8, 144), (MISTRAL, 128), (GEMMA, 80), (OSS, 36)): self.assertEqual(fits.notes(config)[0], kb * 1024)
        self.assertEqual(fits.notes(QWEN27)[3], "2 x 16 x 4 x 256 x 2"); self.assertEqual(fits.notes(GEMMA)[1], 2 * 50 * 16 * 256 * 2 * 1024); self.assertEqual(fits.notes(QWEN27)[1], 0)

    def test_it_says_when_it_does_not_know(self):
        for extra in (dict(kv_lora_rank=512), dict(index_topk=512), dict(compress_ratios=[0, 4]), dict(indexer_budget=2048), dict(num_kv_shared_layers=18), dict(layer_types=["something_new"] * 36)):
            self.assertIsNone(fits.notes({**QWEN8, **extra}), extra)
        self.assertIn("I can't tell", say({**QWEN8, "kv_lora_rank": 512}, FILES, "96", "32k", "1"))

    def test_files(self):
        self.assertEqual(fits.file_size(FILES), 30866866928)
        self.assertEqual(fits.file_size(FILES + [{"path": "consolidated.safetensors", "size": 9}, {"path": "original/model.safetensors", "size": 9}]), 30866866928)

    def test_the_three_answers_of_the_film(self):
        self.assertIn("36.7 GB, and the card has 76.8 to use\nFITS.", say(QWEN27, FILES, "96", "128k", "1"))
        ten = say(QWEN27, FILES, "96", "128k", "10"); self.assertIn("DOES NOT FIT on one card. Take 2. One card has room for about 6.", ten)
        self.assertIn(ten.strip(), (HERE / "README.md").read_text())
        self.assertIn("48.7 GB, and the card has 76.8 to use\nFITS.", say(QWEN27, FILES, "96", "32k", "10"))

    def test_notes_are_copied_over_too_many_cards(self):
        model, card = 378.3 * GB, 96 * GB; chats = fits.notes(QWEN397)[0] * 32768 * 10
        self.assertEqual(fits.cards(model, chats, card, 2), 8); self.assertEqual(fits.cards(model, chats * 7, card, 2), None); self.assertEqual(fits.cards(model, chats * 7, card, 8), 8)

    def test_readme_table(self):
        text = (HERE / "README.md").read_text()
        for name, config in (("Qwen/Qwen3-8B", QWEN8), ("mistralai/Mistral-7B-Instruct-v0.3", MISTRAL), ("google/gemma-4-31b-it", GEMMA), ("Qwen/Qwen3.8-27B-FP8", QWEN27), ("openai/gpt-oss-120b", OSS), ("Qwen/Qwen3.5-397B-A17B-FP8", QWEN397)):
            kb, chat = re.search(re.escape(name) + r" \| [\d.]+ GB \| (\d+) KB \| ([\d.]+) GB", text).groups(); token, window = fits.notes(config)[:2]
            self.assertEqual(int(kb), token / 1024, name); self.assertAlmostEqual(float(chat), (token * 32768 + window) / GB, delta=.051, msg=name)
        self.assertIn(f"{len((HERE / 'fits.py').read_text().splitlines())} lines", text)


if __name__ == "__main__":
    unittest.main()
