# API, CLI, MCP: who brings the manual?

One question, three ways for an AI to ask it. The answer sits on my own little shelf of 320 AI models. Before this page its addresses were nowhere on the web, so no AI could know them by heart.
It belongs to a film of 6½ minutes on the channel [Jack Explains AI](https://www.youtube.com/channel/UCTPPN08qXRrEJ6aFoFvxo1w). Python 3.9 or newer, no packages, no key. Everything runs on your own computer.

```
git clone https://github.com/jcaiagent7143-ui/linkdigest-mcp
cd linkdigest-mcp/explainers/17-api-cli-mcp
python3 server.py                                        # the API and the MCP server, leave it running
```

In a second window:

```
curl 'http://127.0.0.1:8123/v3/pick?kind=translation&top=3'      # the API: you have to know the address
python3 shelf --help                                              # the CLI: the manual is in the box
python3 shelf pick translation --top 3
curl http://127.0.0.1:8123/mcp -d '{"id":1,"method":"tools/list"}'   # MCP: it says itself what it can do
python3 notebook.py                                               # watch who asks for what
```

| file | lines | what it is |
| --- | --- | --- |
| [server.py](server.py) | 45 | the API, and a notebook of everybody who asks |
| [MANUAL.md](MANUAL.md) | 77 words | the page an AI needs for it |
| [shelf](shelf) | 13 | the CLI. It asks the API |
| [mcp_door.py](mcp_door.py) | 20 | the MCP server. It asks the API too |

## Try it with your own AI

Start `python3 server.py api` (the API alone) and say to an AI that may use a terminal:

> Which model for turning speech into text was downloaded most in the last 30 days? The web API at http://127.0.0.1:8123 knows it. Ask it with curl. Do not look at other files on this computer.

Then give it [MANUAL.md](MANUAL.md) and ask again. For MCP start `python3 server.py` and tell your app where it is:

```
codex mcp add shelf --url http://127.0.0.1:8123/mcp
claude mcp add --transport http shelf http://127.0.0.1:8123/mcp
```

## What came out for us

GPT-6 Luna in Codex, medium effort, 2 January 2027, one Mac, six runs each.

| | right | what it read first |
| --- | --- | --- |
| my shelf, API, no manual | 0 of 6 | it tried 14 to 32 addresses and gave up: [tries.txt](tries.txt) |
| my shelf, API and MANUAL.md | 6 of 6 | 77 words |
| my shelf, CLI | 6 of 6 | its `--help` |
| my shelf, MCP | 6 of 6 | the list of tools |
| Hugging Face, API | 6 of 6 | nothing. The manual has 50,091 words, and it typed the address at once |
| Hugging Face, CLI `hf` | 6 of 6 | help pages, 766 words |
| Hugging Face, MCP server | 3 of 6 | the list of tools. Three runs got "429, too many requests"; we had no account |

- **They aren't rivals.** In [notebook_of_the_film.txt](notebook_of_the_film.txt) all three end at the same address, `/v3/pick?kind=automatic-speech-recognition`.
- **Does MCP fill the memory?** GitHub's MCP server v2.4.2 switches on 47 tools, and their names, descriptions and fields are 13,470 tokens (counted with o200k_base). We handed that published list to Codex from a small server of our own and wrote "Say OK": 10,531 tokens without the tools, 10,537 with them. Codex looks the rest up when it needs a tool. Claude Code does so too, by default since version 2.1.7. Not every app does.
- **What we can't say:** which limit we ran into at Hugging Face, and how another AI would do. Six runs are six runs.

## Where things come from

- The list on the shelf: public numbers from <https://huggingface.co/models>, 2 January 2027. "Downloads" counts every fetch of certain files, not people: <https://huggingface.co/docs/hub/models-download-stats>
- Hugging Face's manual for programs: <https://huggingface.co/.well-known/openapi.md>, its limits: <https://huggingface.co/docs/hub/rate-limits>
- MCP: <https://modelcontextprotocol.io>
- GitHub's MCP server: <https://github.com/github/github-mcp-server>
- Claude Code and many tools: <https://code.claude.com/docs/en/mcp>

Hugging Face, GitHub, OpenAI and Anthropic had no part in this.
