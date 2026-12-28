# What did Mia order?

Try the same question three times. Watch the bars change when you turn the temperature down, then build a sign for a café. Both little writers are already trained in `writer.pt`. Everything runs on your computer.

The film: [How AI Picks the Next Word, Explained From Zero](https://youtu.be/LjN43XCnHi8) (8 minutes), lesson 5 of [Jack Explains AI](https://www.youtube.com/channel/UCTPPN08qXRrEJ6aFoFvxo1w). Python 3.10 or newer and PyTorch, nothing else. No graphics card, no account.

## Try it: five steps

```bash
git clone https://github.com/jcaiagent7143-ui/linkdigest-mcp
cd linkdigest-mcp/explainers/05-next-word
python3 -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install torch
python next.py "What did Mia order?"
```

Tea should lead. The last line tells you which piece won this draw.

Then open the page with the dials: `python page.py`, leave that window open, and go to <http://localhost:8080>. If the port is taken, run `python page.py 8081` and use the address it prints.

Set **Temperature** to **0** and press **Again × 3**. All three replies should start with tea and reach a cup: it works. Press **Reset**, then **Draw one**. The box grows, and the list now describes what comes *after* the new piece. Stop the page with Control-C when done.

## Make it fail

- **Reset** and guess what will disappear. Move only **Top-p** to **0.80**. The biggest shares add up to the mark when you include cake. Soup goes gray. Click **100 draws**. Expect only tea and cake. Try `python next.py "What did Mia order?" --temperature 1 --top-p 0.8` in another terminal in the same copy.
- Type `Elm cafe opens at`, set temperature to zero, click **Write 20 pieces**. Watch for the repeated invitation after the story runs out.
- Try `What did Mia order? sushi`. The page names unfamiliar words. It also flags punctuation outside its list. Use `cafe` without an accent in the box.
- In **Café sign** choose **east**, temperature **0**, top-p **1**, then **Try an hour**. Six is wrong. Press **Use schedule** for nine. Leave **M** in the box. **20 tries** produces the same name at zero. Raise temperature to **1.5** and click **20 new names**. Read a few aloud. Select one, **Open sign**, then **Save sign** to keep the standalone HTML file.
- The shortlist keeps distinct names of 4–8 letters absent from our practice list, stopping at 20 or 400 tries. A fixed choice gets one try. A short or empty list can happen. An unfamiliar string may be awkward or already in use elsewhere.

## How a draw works

The model scores the next piece. In [choose.py](choose.py) the ten lines of `choose` take scores, temperature, top-p and a random number from zero up to but excluding one. They return score order, shares in that order and the original index drawn. At zero temperature, take the leader. Else subtract the largest score for numerical stability, divide by temperature and exponentiate. Dividing these weights by their sum gives shares (softmax). Keep the shortest leading group reaching top-p, including the piece that crosses it. Divide by the kept total and draw. The code compares cumulative weights directly to avoid extra divisions. At top-p zero we keep one. Ties follow list order.

| What happens | Try | Measure |
| --- | --- | --- |
| Names sound alike | Raise temperature | Distinct usable names per batch |
| Stray words appear | Restore temperature to 1, lower top-p | How many good choices disappear |
| Same wrong hour | Read the schedule | Wrong hours and good answers delayed |

## Results with the included file

`python count.py` checks 100,000 draws, then runs the same questions at each setting. Each row uses 100 nine-piece replies to Mia, 100 hour draws for each of 48 branches and 25 batches of 20 name attempts from M. Name columns show the middle count after sorting the batches, before retrying. New uses the shortlist rule.

| Temperature | Top-p | Different replies | Right hours / 4,800 | Different names | New |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 1 | 1 | 3,700 | 1 | 0 |
| 0.7 | 1 | 3 | 3,703 | 18 | 2 |
| 1 | 1 | 6 | 3,669 | 19 | 3 |
| 1.5 | 1 | 50 | 3,193 | 20 | 9 |
| 1 | 0.8 | 2 | 3,699 | 18 | 2 |

At zero, 19 of 64 continuations repeated a run of three pieces within 20 pieces. With the original shares, sending every branch below 80% for human review caught 7 of 11 wrong leaders and delayed 3 correct answers. Four errors escaped. A direct lookup got all 48 right. Try your own questions with checked answers before choosing a threshold.

## Files and limits

- [stories.py](stories.py) makes 8,816 stories, the branch schedule, 96 invented practice names and exact next-piece counts.
- [train.py](train.py) trains two small transformers from scratch on the CPU. Each learns to guess the next item using only earlier text and the current item. `python train.py` **replaces** both models in your copy. Restart the page afterward.
- [choose.py](choose.py) handles a single draw and includes a distribution test. Run `python choose.py`.
- [next.py](next.py) prints ten choices and the remaining share. It also runs the repeated draws for the other tools.
- [page.py](page.py) serves the controls and sign locally. [count.py](count.py) measures the results. Use `python count.py --json` for individual branches and recorded examples.

The story writer has 311 words plus two punctuation marks. It sees the last 32 pieces. The practice column counts exact full beginnings that have a following piece. A dash means no such example. Both the box and the sign use invented data. The hour test checks recall of familiar lines. Repeated draws from one saved model tell us about these settings on these prompts. A longer output can run beyond the end of a practice story. More variety alone says little about quality.

[How top-p works](https://arxiv.org/abs/1904.09751) · [Why a service can vary at zero](https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/)
