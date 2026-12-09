# Setting up the `gmail` CLI in a project

Requires [Bun](https://bun.sh). The user does steps 1, 3 and 4; the agent may do step 2 and must never see
the client secret.

1. **A Google Cloud OAuth client** of type *Desktop app*, with the Gmail API enabled. The steps (project,
   consent screen, Internal vs External, why an External app in Testing loses its tokens after 7 days):
   [The Google Cloud app](https://github.com/kedrzu/nzyme/tree/main/packages/google-auth#the-google-cloud-app).
   One client serves any number of accounts and projects.

2. **`.gmail-cli.json` at the project root.** The agent may create it with the client id (not a secret) and
   an empty `clientSecret`:

   ```json
   {
       "clientId": "123-abc.apps.googleusercontent.com",
       "clientSecret": "",
       "accounts": ["me@example.com"]
   }
   ```

   Optional keys: `accounts` (emails or `*@domain` globs the project may use; every signed-in account when
   absent), `labels` (`groups`, `require`, `archiveMarkers`, `views`) and `reply` (`locale`, `timeZone`).
   Their meaning: the [`@nzyme/gmail-cli` README](https://github.com/kedrzu/nzyme/tree/main/packages/gmail-cli#standalone-binary).
   An unknown key is an error.

   A Desktop client's secret is not confidential in Google's model, so the file may be committed when the
   team shares the client. Otherwise add `.gmail-cli.json` to `.gitignore`.

3. **The user pastes the client secret** into `clientSecret` in their editor.

4. **The user signs in:** `bunx @nzyme/gmail-cli@latest auth` (add `--login-hint me@example.com` to preselect
   the account). It opens the browser and stores the refresh token in the OS keychain, in a scope per client
   id: projects using the same client share the sign-in.

Check with `bunx @nzyme/gmail-cli@latest accounts`.

| Error | Fix |
|---|---|
| `No .gmail-cli.json found in …` | Step 2, or set `GMAIL_CLI_CONFIG` to the file |
| `… has no GMAIL token` / no usable account | Step 4 for that account |
| `not allowed` next to an account | Add it to `accounts` |
| `invalid_grant` | Token expired or revoked (Testing apps: 7 days): sign in again |
| `invalid_client` | Wrong or rotated client secret in the file |
| A keychain error on Linux | Install libsecret and run a desktop session (D-Bus); headless machines are not supported |
