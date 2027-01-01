# LinkDigest plugin for Hermes Agent

Gives [Hermes Agent](https://hermes-agent.nousresearch.com) the words of a video or a post from its link: what is said, with times, the text on screen and in the pictures, the caption and the key points. It connects Hermes to the hosted MCP server of [LinkDigest](https://linkdigest.dev/?ref=hermes).

It reads Douyin, Xiaohongshu (RedNote), Bilibili, WeChat articles, Kuaishou, Weibo, TikTok, YouTube, X and Instagram.

## What you can ask

- "What is said in this Douyin video? Give me the transcript and three key points." (with the link)
- "Translate this RedNote post into English, the text in its pictures too."
- "Read these five links and tell me how each one opens."

## Install

```bash
hermes plugins install linkdigest
hermes plugins enable linkdigest
hermes mcp login linkdigest
```

Then start a new Hermes session. The login opens linkdigest.dev in your browser. A new account starts with 5 credits, no card. After that 250 credits are $5: see [prices](https://linkdigest.dev/pricing?ref=hermes).

## Before you install

- The package is configuration and one skill in plain text. It ships no code, installs nothing and runs no commands.
- Every call goes to `https://linkdigest.dev/mcp/oauth` and reaches your own LinkDigest account. Only the link or the search words of that call are sent, with its options.
- The server decides the tool list at run time, so the pinned commit does not cover it. Today: `digest_url`, `search_links`, `compare_links`, `check_balance`, `list_batches`.
- Calls spend your credits. A post with up to 6 pictures costs 1, a video 1 plus 1 for each started minute, a search 1 to 4. A link that cannot be read costs nothing.
- The server is marked `untrusted`, so Hermes asks before its calls. Answer **Always** for a tool you want to use in a schedule.
- It reads public posts only. It posts nothing and asks for no account of any platform.
- Hermes stores the sign-in. The package sends no telemetry.

## Support

[support@linkdigest.dev](mailto:support@linkdigest.dev) and the [documentation](https://linkdigest.dev/docs)

MIT. The licence covers this package, not the LinkDigest service. LinkDigest is an independent product and has no partnership with Nous Research.
