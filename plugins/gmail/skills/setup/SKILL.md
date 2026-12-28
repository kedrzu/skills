---
name: setup
description: Set up or repair Gmail access for the `gmail` CLI in this project - the Google Cloud OAuth client, `.gmail-cli.json`, the sign-in, a check. Use when the user wants Gmail connected to this project, pastes OAuth client details someone shared with them, or a `gmail` command fails with "No .gmail-cli.json found", `not signed in`, `invalid_grant` or `invalid_client`.
user-invocable: true
---

# /gmail:setup — connect Gmail to this project

Arguments passed: `$ARGUMENTS`

The `gmail` skill of this plugin runs `bunx @nzyme/gmail-cli@latest`. It needs three things, and this skill
walks through them in order, skipping what is already done:

1. **An OAuth client**: a Google Cloud *Desktop app* client (id + secret) with the Gmail API enabled.
2. **`.gmail-cli.json`** at the project root, naming that client and the allowed mailboxes.
3. **A sign-in** per mailbox, which stores a refresh token in the OS keychain.

```bash
GMAIL="bunx @nzyme/gmail-cli@latest"
```

## 0. Status

- `bun --version`. Missing → ask the user to install it (`curl -fsSL https://bun.sh/install | bash`, or
  `brew install oven-sh/bun/bun`) and to open a new terminal; it is the only runtime needed.
- `$GMAIL accounts`. It lists the usable mailboxes, or fails with the reason; act on the first problem
  with the table at the end. When it lists the mailboxes the user wants, run the check in step 4 and stop.

## 1. The OAuth client

Ask where the client comes from, unless the conversation already says:

- **Someone shared theirs** (a family member, the team): they sent a client id
  (`…apps.googleusercontent.com`) and a secret (`GOCSPX-…`). Use them as given. The owner must also let the
  new address in, see "Sharing a client" below; if the user does not know whether that happened, say so and
  go on: the sign-in in step 3 is the test.
- **A JSON file downloaded from the Cloud console** (`client_secret_….json`): take its path, never open it
  with Read or `cat`, and fill the config from it in step 2.
- **None yet**: walk the user through
  [The Google Cloud app](https://github.com/kedrzu/nzyme/tree/main/packages/google-auth#the-google-cloud-app)
  (project, Gmail API, consent screen, a **Desktop app** client). For `@gmail.com` accounts choose
  *External* and then *Publish app*: an app left in *Testing* loses its tokens every 7 days. For a
  Workspace company, *Internal*.

A Desktop client's secret is not confidential in Google's model: it ships inside every desktop app and only
identifies the app, while access to a mailbox needs that mailbox owner's sign-in. Even so, do not print it
back, and do not echo it in summaries.

## 2. `.gmail-cli.json`

Write it at the project root (the CLI looks from the working directory upwards; `GMAIL_CLI_CONFIG=<path>`
points elsewhere). Keep any keys already in the file.

```json
{
    "clientId": "123-abc.apps.googleusercontent.com",
    "clientSecret": "GOCSPX-…",
    "accounts": ["me@example.com"]
}
```

From a downloaded client JSON, without the secret passing through the transcript:

```bash
python3 - "$HOME/Downloads/client_secret_….json" <<'EOF'
import json, os, sys
c = next(iter(json.load(open(sys.argv[1])).values()))
path = ".gmail-cli.json"
cfg = json.load(open(path)) if os.path.exists(path) else {}
cfg.update(clientId=c["client_id"], clientSecret=c["client_secret"])
json.dump(cfg, open(path, "w"), indent=4)
print("clientId:", c["client_id"])
EOF
```

- `accounts`: the mailboxes this project may use (addresses or `*@domain` globs). Ask which; when unset,
  every mailbox signed in with this client is usable, in every project that shares the client.
- `labels` and `reply` are optional: label rules and the reply quote's locale. Add them only when the user
  describes such a workflow, from the
  [`@nzyme/gmail-cli` README](https://github.com/kedrzu/nzyme/tree/main/packages/gmail-cli#gmail-clijson).
  An unknown key is an error.
- Git: if the project is a repository, add `.gmail-cli.json` to `.gitignore` unless the user wants it
  committed (a team sharing one client may); a public repository → always ignore it.

## 3. Sign in — the user does it

The sign-in opens a browser where the user picks the account and grants access, so the agent never runs
`auth` itself. Ask the user to type, in this session:

```
! bunx @nzyme/gmail-cli@latest auth --login-hint me@example.com
```

and to repeat it for each mailbox. On the consent screen:

- "Google hasn't verified this app" → *Advanced* → *Go to … (unsafe)*. Expected for a personal app: Google
  does not verify apps with Gmail scopes for private use. Continue only when the client is the user's own
  or comes from someone they trust.
- Tick every checkbox; a missing permission fails the sign-in.

Tokens go to the OS keychain, scoped per client id; nothing is written to the project.

## 4. Check

`$GMAIL accounts` lists the mailbox, then a real read: `$GMAIL search "in:inbox" --limit 3`. Tell the user
it works and that the `gmail` skill takes it from here.

## Sharing a client

To let another person use your Google Cloud app (family, a colleague without their own app):

- App in **Testing**: add their address under *Google Auth Platform → Audience → Test users*, or they get
  `access_denied`; their tokens, like yours, expire after 7 days. App **in production** (published): nothing
  to add.
- Send them the client id and secret, the install commands and the hint to run `/gmail:setup`. They sign in
  with their own account; the app's owner gains no access to their mail.

## Errors

| Error | Fix |
|---|---|
| `No .gmail-cli.json found in …` | Step 2, or `GMAIL_CLI_CONFIG` |
| `… has no GMAIL token` / no usable account | Step 3 for that mailbox |
| `not allowed` next to an account | Add it to `accounts` |
| `access_denied` | App in Testing and the address is not a test user: the app's owner adds it |
| `org_internal` | Internal (Workspace) app, account from outside: use a client of the account's own organisation |
| `invalid_grant` | Token expired (Testing apps: 7 days) or revoked: step 3 again |
| `invalid_client` | Wrong id or secret in the file, or the client was deleted or rotated |
| `redirect_uri_mismatch` | A *Web application* client: create a *Desktop app* one |
| A keychain error on Linux | Install libsecret and run a desktop session (D-Bus); headless machines are not supported |
