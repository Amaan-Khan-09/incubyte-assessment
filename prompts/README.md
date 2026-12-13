# AI chat history

Tool: Claude Sonnet 5.5 in Claude Code (VS Code extension).

These are the session logs as Claude Code saved them. The only changes are
redactions of credentials, email addresses, account ID numbers, the local user name in file
paths, and names of unrelated projects and account connectors, marked `[REDACTED-...]`
or replaced by `user`.

## Reading them

Each file is in JSON Lines format, one record per line. Lines with
`"type":"user"` hold the messages sent to the assistant (and the results of its
tool calls), and lines with `"type":"assistant"` hold its replies and tool calls.
The long encoded blocks are screenshots of the app and pages of the assessment
brief, stored the way the tool stores them. Most other lines are the tool's own
bookkeeping. The files are too large for GitHub to preview; download them to read.

To print only the conversation, without changing the files, run from the
repository root (PowerShell or bash):

    python -c "import json,sys; sys.stdout.reconfigure(encoding='utf-8'); [print(o['type'].upper(), ':', b['text'] if isinstance(b,dict) else b) for l in open(sys.argv[1],encoding='utf-8') for o in [json.loads(l)] if o.get('type') in ('user','assistant') and not o.get('isMeta') for c in [o['message']['content']] for b in (c if isinstance(c,list) else [c]) if isinstance(b,str) or b.get('type')=='text']" prompts/claude-code-session-2.jsonl
