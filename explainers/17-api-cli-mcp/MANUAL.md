# The shelf: web API, version 3

Base address: http://127.0.0.1:8123

## GET /v3/pick
The most wanted models for one kind of job, best first.
- `kind` (needed): the kind of job, see /v3/kinds
- `by`: `taken` (downloads in the last 30 days, this is the default) or `hearts` (likes)
- `top`: how many, 10 if left out

Answer: a list of `{"name", "job", "taken", "hearts", "licence", "since"}`

## GET /v3/kinds
The list of all kinds of jobs.
