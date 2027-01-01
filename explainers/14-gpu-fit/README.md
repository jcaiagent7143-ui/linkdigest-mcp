# How much VRAM does an LLM need?

One rule, three numbers from a small public text file, and a program of 58 lines that does the sum for you. It never downloads the model.
The film: [How Much VRAM Does an LLM Need? 1 User Fits, 10 Don't](https://youtu.be/r-bpJzPr-5U), 6 minutes, from the channel [Jack Explains AI](https://www.youtube.com/channel/UCTPPN08qXRrEJ6aFoFvxo1w). Python 3.9 or newer, no packages. It uses `curl`, which every Mac, Windows 10 and later, and most Linux machines have.

## Run it

```
git clone https://github.com/jcaiagent7143-ui/linkdigest-mcp
cd linkdigest-mcp/explainers/14-gpu-fit
python3 fits.py Qwen/Qwen3.8-27B-FP8 96 128k 1      # the model, the card in GB, the longest chat, people at the same moment
python3 fits.py Qwen/Qwen3.8-27B-FP8 96 128k 10     # ten people
python3 fits.py Qwen/Qwen3.8-27B-FP8 96 32k 10      # ten people, shorter chats
python3 fits.py YOUR/MODEL                          # only what the model needs
```

The second one answers:

```
model files      28.7 GB
notes              64 KB a token (2 x 16 x 4 x 256 x 2)
one chat          8.0 GB for 128k tokens
10 at once       80.0 GB
together        108.7 GB, and the card has 76.8 to use
DOES NOT FIT on one card. Take 2. One card has room for about 6.
```

## The rule

**model files + notes for one token × longest chat × people at the same moment, all under 80% of the card**

- **Model files:** the whole model lies in the card's memory (VRAM) all the time. Take the size of the published files, not the name: `Qwen3.5-27B-GPTQ-Int4` says 4 bits, and its files are 28.2 GB against 28.7 GB in 8 bits, because 10.7 of its 27.8 billion numbers stayed at 16 bits.
- **Notes:** the KV cache. For every token the model keeps a key and a value in each layer that looks back at every word. It grows with the chat, and every chat has its own.
- **People at the same moment:** the ones waiting for an answer in your busiest minute, not everybody with an account.
- **80%** is a habit, not a law. The server program needs room too. vLLM itself takes 92% or more if you don't tell it otherwise.

Hugging Face shows 30.9 GB for the first model. It counts 1 GB = 1000³ bytes, a card counts 1024³, so on the card it is 28.7.

## The notes by hand

```
curl -sLO https://huggingface.co/Qwen/Qwen3.8-27B-FP8/raw/main/config.json
grep -c '"full_attention"' config.json                       # 16 layers write down every word
grep -E '"(num_key_value_heads|head_dim)"' config.json       # 4 heads, 256 numbers each
python3 -c "print(2 * 16 * 4 * 256 * 2)"                     # key and value, 2 bytes for each number: 65536 bytes = 64 KB
```

- No `layer_types` in the file? Then every layer counts: take `num_hidden_layers`.
- No `head_dim`? It is `hidden_size` divided by `num_attention_heads`.
- `linear_attention` layers keep one small summary of a fixed size, so the sum leaves them out. `sliding_attention` layers keep only the last few hundred or thousand tokens; the program adds them once for each chat.

## Some models (1 January 2027, notes in 16 bits)

| Model | Files | Notes for one token | One chat of 32k tokens |
| --- | --- | --- | --- |
| Qwen/Qwen3-8B | 15.3 GB | 144 KB | 4.5 GB |
| mistralai/Mistral-7B-Instruct-v0.3 | 13.5 GB | 128 KB | 4.0 GB |
| google/gemma-4-31b-it | 58.3 GB | 80 KB | 3.3 GB |
| Qwen/Qwen3.8-27B-FP8 | 28.7 GB | 64 KB | 2.0 GB |
| unsloth/Qwen3.8-27B-NVFP4 | 21.8 GB | 64 KB | 2.0 GB |
| openai/gpt-oss-120b | 60.8 GB | 36 KB | 1.1 GB |
| Qwen/Qwen3.5-397B-A17B-FP8 | 378.3 GB | 30 KB | 0.9 GB |

The size of a model tells you nothing about the size of its notes.

## Doesn't fit? Four things to turn

1. Shorter chats: 32k instead of 128k makes every chat's notes four times smaller (`--max-model-len` in vLLM).
2. Fewer people at the same moment. Nothing breaks if more come: vLLM puts them back and goes on when there is room, so they wait.
3. Smaller files: a version in fewer bits. Look at the size of its files.
4. One more card. But don't cut one model over more cards than it has KV heads: the notes are copied then, and the program counts that.

## What this sum leaves out

- **We have no such card.** Nothing here was run on a GPU. It is a sum, checked against numbers that other people published.
- **It is a little too friendly.** Somebody measured Qwen3.8-27B on a real machine with vLLM and 8-bit notes: 37,169 bytes for each token, where this sum gives 32,768. That is 13% more, and a good reason for the free fifth.
- **Speed.** A model that fits can still be slow.
- **Other programs.** The sum is for servers that keep 16-bit notes as they are needed, like vLLM. For 8-bit notes set `BYTES = 1`. A server that shares the same beginning between chats needs less.
- **Models that store their notes in another way.** For DeepSeek V3 and V4, Qwen 4 and some others the program says "I can't tell". Look at the maker's page or at [vLLM's recipes](https://recipes.vllm.ai). A name like Qwen4-35B-A3B hides 20 billion more numbers, a table that vLLM keeps in the computer's normal memory.
- **Training.** That needs much more.

## Where the numbers come from

- The `config.json` and the file lists of the models named above, on huggingface.co
- Cards: [RTX PRO 6000 Blackwell, 96 GB](https://www.nvidia.com/en-us/data-center/rtx-pro-6000-blackwell-server-edition/) and [GeForce RTX 5090, 32 GB](https://www.nvidia.com/en-us/geforce/graphics-cards/50-series/rtx-5090/)
- vLLM: [engine arguments](https://docs.vllm.ai/en/latest/configuration/engine_args.html) (its share of the card), [optimization](https://docs.vllm.ai/en/latest/configuration/optimization.html) (what happens when the notes don't fit), [`get_num_kv_heads`](https://github.com/vllm-project/vllm/blob/main/vllm/config/model.py) (copies when there are more cards than heads)
- The measurement: [NVIDIA developer forum, Qwen3.8-27B-NVFP4 on a single DGX Spark](https://forums.developer.nvidia.com/t/qwen3-8-27b-nvfp4-on-a-single-dgx-spark-up-to-1m-context-vllm-mtp-measurements/380244)
- The old rule "model size × 1.2", which asks neither for the people nor for the length of their chats: [Modal, 2024](https://modal.com/blog/how-much-vram-need-inference)

No maker named here had a part in this.
