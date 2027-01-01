# How much memory does Qwen 4 need?

An answer before the 30 GB download: 60 lines that say which file of Qwen4-35B-A3B should run on your Mac or your graphics card with llama.cpp, and how long your chat may get.
The film: [How Much Memory Does Qwen 4 Need? 8 to 64 GB](https://youtu.be/SllKZHPBwmA), 6 minutes, from the channel [Jack Explains AI](https://www.youtube.com/channel/UCTPPN08qXRrEJ6aFoFvxo1w). Python 3.9 or newer, no packages, no model.

**We calculated this and did not run the model.** The sum is held against 14 tries that other people made on real Macs: 12 right, 2 wrong, and both times it said no and the model ran.

```
git clone https://github.com/jcaiagent7143-ui/linkdigest-mcp
cd linkdigest-mcp/explainers/15-qwen4-memory
python3 will_it_run.py 24             # a Mac with 24 GB
python3 will_it_run.py 24 128k        # the same, with a longer chat
python3 will_it_run.py card 12 32k    # a PC, its graphics card has 12 GB
python3 will_it_run.py --test         # the 14 tries, one by one
```

## The sum

**the part of the file that must be on the graphics chip + 1 GB for the program + 1 GB for every 32K tokens of chat**

- **The part on the chip.** A big part of every download (10.7 GB, in the two biggest files 20.3) is a table to look things up. llama.cpp reads 16 short rows of it for each token (1,152 bytes) and can leave the rest on the disk.
- **The program:** 1 GB. **The chat:** 30 KB a token, measured by ComputingForGeeks on a real card. 20 KB are the notes (10 layers x 2 heads x 256 numbers x key and value x 2 bytes), 5 KB are an index that is kept twice ([`indexer_kpool_row = 2; // raw key | pooled key`](https://github.com/ggml-org/llama.cpp/blob/master/src/models/qwen4exp.cpp)), the rest looks like scratch space. 32K tokens are 0.9 GB, rounded up to 1.
- **The room.** macOS doesn't give the graphics chip all of the memory. `llama-server --list-devices` prints the limit and needs no model.

| File | Download | The table in it | On the graphics chip |
| --- | --- | --- | --- |
| UD-IQ1_M | 21.4 GB | 10.7 GB | 9.9 GB |
| UD-IQ2_XXS | 22.3 GB | 10.7 GB | 10.8 GB |
| UD-IQ2_M | 24.8 GB | 10.7 GB | 13.3 GB |
| UD-IQ3_XXS | 26.8 GB | 10.7 GB | 15.3 GB |
| UD-IQ4_XS | 29.8 GB | 10.7 GB | 18.2 GB |
| UD-Q4_K_M | 32.8 GB | 10.7 GB | 21.2 GB |
| UD-Q6_K | 47.4 GB | 20.3 GB | 25.9 GB |
| UD-Q8_K_XL | 59.0 GB | 20.3 GB | 36.2 GB |

1 GB = 1024³ bytes, the way memory is sold. Hugging Face counts 1000³ and shows bigger numbers.

## The biggest file the sum allows

| Mac | For the graphics chip | Chat of 8K | Chat of 32K | Chat of 128K |
| --- | --- | --- | --- | --- |
| 16 GB | 11.8 GB | UD-IQ1_M | none | none |
| 24 GB | 17.8 GB | UD-IQ3_XXS | UD-IQ3_XXS | UD-IQ2_XXS |
| 32 GB | 25.0 GB | UD-Q4_K_M | UD-Q4_K_M | UD-IQ4_XS |
| 36 GB | 28.1 GB | UD-Q6_K | UD-Q6_K | UD-Q4_K_M |
| 48 GB | 37.4 GB | UD-Q6_K | UD-Q6_K | UD-Q6_K |
| 64 GB | 51.8 GB | UD-Q8_K_XL | UD-Q8_K_XL | UD-Q8_K_XL |

24 GB is our own Mac, the other limits stand in public logs. On 16 GB the sum allows only the 1-bit file. Kingy ran the 2-bit file UD-IQ2_XXS there; the command printed for that Mac has `--no-mmproj --ubatch-size 128` in it, and we think that is why.

## A PC

Every layer has 256 experts and uses 8 of them for a token, so the experts can wait in the normal memory: all of them with `--cpu-moe`, or as many as needed with `--fit on` in llama.cpp. `card` shows both ends. For UD-IQ2_M, a chat of 128K tokens and all experts outside the sum says 6.7 GB on the card; Kingy measured about 6.4 GB on a gaming laptop with an 8 GB card and `--fit on`, at 25 tokens a second.

## What the sum leaves out

- **It is careful on purpose.** With cheaper chats it would get 13 of the 14. Too careful costs you one try, too friendly costs you a 30 GB download.
- **No sum gets all 14.** On the same kind of Mac, with the same file, a chat of 8K crashed for one tester and a chat of 32K ran for the other. Their commands were different.
- **Speed**, and **other programs**: Ollama and MLX need another sum. In December Ollama still loaded the table too.
- **The files change.** `contents.py` reads the list of contents at the head of a file again (about 15 MB) and writes `parts.json`. Numbers here: 1 January 2027.

Your Mac says something else? Tell us its memory, the file, the length of the chat and what happened: then it is 15 tries.

## Where the numbers come from

- The model: <https://huggingface.co/Qwen/Qwen4-35B-A3B>
- The files and how close they stay to the original (Unsloth): <https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF> · <https://unsloth.ai/docs/models/qwen4>
- The tries on real Macs (MacDuty): <https://macduty.com/guides/qwen4-35b-a3b-on-mac-mini-m6-16gb> · <https://macduty.com/guides/qwen4-35b-a3b-on-mac-mini-m5-pro>
- The tries on real Macs, the 8 GB laptop and Ollama (Kingy): <https://kingy.ai/blog/qwen4-35b-a3b-benchmarks-pricing-specs/>
- The chat measured on a real card (ComputingForGeeks): <https://computingforgeeks.com/?p=207891>
- The line of code that keeps the index twice (llama.cpp): <https://github.com/ggml-org/llama.cpp/blob/master/src/models/qwen4exp.cpp>

Nobody named here had a part in this.
