# CLAUDE.md

Guidance for Claude Code when working in this repository.

## What this repository is

A personal **Claude Code plugin marketplace** (`kedrzu-skills`) holding reusable skills
that are shared across projects. It is not an application: the deliverable is the
manifests and the Markdown inside them. The exception is a plugin that carries its own
MCP server code (see "Plugins with server code"); there is still no build step.

Other projects consume it with:

```bash
claude plugin marketplace add kedrzu/skills
claude plugin install <plugin-name>@kedrzu-skills
```

## Layout

```
.claude-plugin/marketplace.json   # marketplace catalog (required, repo root)
plugins/<plugin-name>/            # one installable plugin per directory
  .claude-plugin/plugin.json      # plugin manifest
  skills/<skill-name>/SKILL.md    # one skill per subdirectory
  skills/<skill-name>/...         # optional scripts/, references/, assets/
```

`metadata.pluginRoot` is `./plugins`, so a marketplace entry may use the bare
directory name as its `source`.

Two directories under `plugins/` are not plugins: `plugins/git-workflow/` and
`plugins/verify/` are this repository's own skills — the `dev` pipeline's contracts for how a
change moves here and how it is proven to work — loaded through the `.claude/skills` symlink,
with no manifest and no marketplace entry.

## Conventions

- **Everything committed here is in English** — manifests, skill bodies, comments,
  README, commit messages. Conversations with the user happen in the user's language, which
  is their own local setting (e.g. a gitignored `CLAUDE.local.md`), never committed.
- Plugin and skill directory names are **kebab-case** and match the `name` field in
  their manifest/frontmatter.
- **Split skills into small, focused plugins** so a project installs only what it
  needs. Cross-plugin reuse is handled by the `dependencies` array (see below), so
  splitting costs nothing — prefer a new plugin over stuffing an unrelated skill into
  an existing one.
- Bump the plugin's `version` (semver) in `plugin.json` whenever its skills change;
  keep it in sync with the `version` in the marketplace entry if one is set.
- Keep `SKILL.md` bodies short and imperative; move long material into sibling files
  (`references/`, `scripts/`) and link to them from `SKILL.md`.
- Reference bundled files from a skill with `${CLAUDE_PLUGIN_ROOT}`, never with an
  absolute path from this machine.
- **Decide who invokes a skill.** A model-invoked skill's `description` sits in the context of
  every session of every project that installs the plugin, so it pays its way only when the
  model has to reach the skill on its own, from what the user says. Otherwise set
  `disable-model-invocation: true`: the description then shows only in the `/` menu, so one
  human-facing line is enough. The Skill tool refuses such a skill, so another skill that needs it
  has the agent read it by path — `${CLAUDE_PLUGIN_ROOT}/skills/<x>/SKILL.md`, or a relative link
  from a reference file whose reader cannot expand the variable. That is why a skill reached only by
  other skills (`dev`'s `pipeline`, `prune`, `rightsize`) carries the flag too, and why the reference
  check fails a file that tells the agent to load or run such a skill by name. For a model-invoked
  one, write one trigger per distinct case, and leave out what the body already says.
- **A skill that needs a secret never asks for it in chat or as an argument** — the
  value would stay in the session transcript. It collects it with `secret.py set` from
  the `secrets` plugin (a masked dialog the agent cannot read), lets its own scripts read
  the stored file, and declares `"secrets"` in `dependencies`. `telegram`'s setup is the
  worked example.

## Workspace and pull requests

Work here runs in Paseo workspaces, several in parallel. Keep the admin off the user: name
the workspace, and get every change into a pull request without asking. The user
reviews and merges.

**Name the workspace** as soon as the first real task is known. Find it with
`mcp__paseo__list_workspaces` (match `cwd` against the working directory) and rename it with
`mcp__paseo__rename_workspace` (omit `workspaceId`) when its title is `null`, the generated
worktree name (e.g. `tasty-squirrel`) or just `skills`. Use a short, task-specific,
imperative title ("Add the whatsapp plugin"). Leave a meaningful title alone; rename only
when the task turns into something clearly different. No Paseo tools → skip.

**Commit, push and open a PR without asking** — this is a standing authorization:

- On `main`, create a task branch first. In the local checkout (`~/Dev/skills`, not a
  worktree) other workspaces may share the directory, so ask once before switching branches.
- At the end of every turn that changed files: run the validation below, commit with a
  WHAT+WHY message (English, imperative subject, as in `git log`), push, then
  - no PR for the branch → `gh pr create` (ready for review, not draft) with a title and a
    short summary of what changed and why;
  - PR already open → push to it, and update its description when the scope grew.
- Bump the version of every plugin whose files changed before pushing — in its `plugin.json`
  and in its `.claude-plugin/marketplace.json` entry; the CI version guard fails on a missing
  bump, and `validate --strict` on a mismatch between the two.
- Confirm the push landed (`git status --porcelain` empty, `HEAD` equals `@{u}`) and end the
  turn with the PR URL.
- Never push to `main` directly, and merge only on the owner's request (the `git-workflow` skill → Land). Skip all of this only when the user says not
  to commit or the work is an explicit throwaway experiment.

The commands for each step — and for stacked PRs and landing — are in the `git-workflow`
skill.

Personal, uncommitted instructions (such as the language for chat and PR comments) live in
a gitignored `CLAUDE.local.md` in the main checkout; `setup.sh` copies it into every new
worktree.

## Adding a skill to an existing plugin

1. Create `plugins/<plugin-name>/skills/<skill-name>/SKILL.md` with frontmatter:

   ```markdown
   ---
   name: <skill-name>
   description: <what it does and when Claude should use it — this is what triggers it>
   disable-model-invocation: true   # only when nothing but the user should invoke it
   ---
   ```

2. Bump `version` in `plugins/<plugin-name>/.claude-plugin/plugin.json` and in the plugin's
   entry in `.claude-plugin/marketplace.json`.
3. Run the validation command below.

The `description` is the only thing Claude sees before loading the skill, so write it
as a trigger: what the skill does *and* the situations that should invoke it.

## Adding a new plugin

1. `mkdir -p plugins/<plugin-name>/.claude-plugin plugins/<plugin-name>/skills`
2. Write `plugins/<plugin-name>/.claude-plugin/plugin.json`:

   ```json
   {
     "name": "<plugin-name>",
     "description": "...",
     "version": "0.1.0",
     "author": { "name": "Michał Kędrzyński" }
   }
   ```

3. Append an entry to `plugins` in `.claude-plugin/marketplace.json`:

   ```json
   { "name": "<plugin-name>", "source": "./plugins/<plugin-name>", "description": "..." }
   ```

4. Add at least one skill and validate.

## Shipping MCP servers with a plugin

A plugin may carry its own MCP servers in **`.mcp.json` at the plugin root** (next to
`.claude-plugin/`, not inside it). They start with the plugin, so a skill that needs a
server does not have to document it as a prerequisite:

```json
{
  "mcpServers": {
    "exa": { "type": "http", "url": "https://mcp.exa.ai/mcp" }
  }
}
```

`${CLAUDE_PLUGIN_ROOT}` and `${VAR:-default}` expand there, which is how an optional API
key is handled (`"Authorization": "${SOME_API_KEY:-}"`).

Weigh what you bundle. A keyless HTTP server with a couple of tools is nearly free; a
local server that needs a runtime and adds dozens of tools is paid for in every session
of every project that installs the plugin. When a server already exists as someone
else's plugin, depend on it instead of copying its config — see below. Either way the
user is asked to trust the server on first use, so installation is never silent.

**Browser automation comes from this marketplace's `browser` plugin, and every skill that drives a
browser depends on it.** It is a skill, not an MCP server, so it costs a session one description
instead of dozens of tool schemas: `browser:browser` drives the `agent-browser` CLI, either on its
own headless Chromium for a project's own app or over CDP into the
[flaneur](https://github.com/kedrzu/flaneur) stealth Chrome for real websites. A skill that needs
the browser says which of the two it wants, tells the agent to load `browser:browser`, and does not
repeat its commands. The dependency is installed *and enabled* transitively, and disabling it is
then refused. Do not add a Playwright MCP server to a skill or a project here.

**Other servers that host projects commonly run themselves** — a language server, a
database client — are not dependencies: a host project that runs its own copy would end up
with two. Name the expectation in
`SKILL.md` instead, and say there what to do when the server is absent.

A skill must still degrade gracefully: say in `SKILL.md` what to do when the server is
missing, because a user can disable it.

## Plugins with server code

A plugin whose MCP server is TypeScript keeps it in `plugins/<name>/server/` as a normal
package (`package.json`, committed `bun.lock`, `src/`, `*.test.ts`) and runs it **from
source with bun** — nothing is built or committed as an artifact. Its `.mcp.json` entry
looks like this:

```json
{ "command": "bun", "args": ["--install=force", "${CLAUDE_PLUGIN_ROOT}/server/src/main.ts", "--project", "${CLAUDE_PROJECT_DIR}"] }
```

- `--install=force` makes bun fetch the dependencies into its global cache on first start and
  ignore any `node_modules` around. Consumers need bun and nothing else; a cold start takes a
  couple of seconds. It does not reliably install the versions `bun.lock` pins: a transitive
  prerelease dependency can differ (a direct `import "playwright-core"` got stable `1.64.0`
  while `@playwright/mcp`, which pins an alpha, got the alpha). CI tests against
  `node_modules` after `bun install --frozen-lockfile` and cannot see this, so a server that must
  share a module instance with a dependency resolves it relative to that dependency
  (`createRequire(import.meta.resolve(dep))`) and tests the real `--install=force` layout.
- `${CLAUDE_PROJECT_DIR}` is how a server learns which project it serves, so per-project
  configuration lives in that project (e.g. `.claude/<plugin>.json`) and machine-wide
  state outside every repository (`~/.claude/<plugin>/`).
- Develop with `bun install && bun test && bunx tsc --noEmit` in `server/`. CI runs the same
  for every `plugins/*/server` and checks that `server/package.json` carries the plugin's
  version.
- Such a package is written to be publishable to npm unchanged (a `bin` entry, no plugin
  paths in the code). Once published, `.mcp.json` switches to `bunx --bun <package>@<version>`.

## Dependencies between plugins

Dependencies exist at **plugin** level, not skill level. When a skill needs another
skill that lives in a different plugin, declare that plugin in the `dependencies`
array of the consuming plugin's `plugin.json`. Claude Code installs and enables
dependencies transitively.

```json
{
  "name": "deploy-kit",
  "version": "1.2.0",
  "dependencies": [
    "core-lib",
    { "name": "secrets-vault", "version": "~2.1.0" }
  ]
}
```

- A **bare string** tracks whatever version the marketplace currently provides. This
  is the default for plugins inside this repository: no git tags needed, the
  dependency is installed from the marketplace's current copy.
- The **object form** adds a semver range (`~2.1.0`, `^2.0`, `>=1.4`, `=2.1.0`).
  Constraints resolve against git tags named `<plugin-name>--v<version>` on this
  repository, so a constrained dependency only works once its releases are tagged
  (see Releases). Add constraints only when a real breaking change makes pinning
  worth the tagging overhead.
- `name` resolves within this marketplace. Depending on a plugin from another
  marketplace requires `marketplace` in the dependency entry *and* that marketplace's
  name listed in `allowCrossMarketplaceDependenciesOn` in `marketplace.json`.
- When several installed plugins constrain the same dependency, the ranges are
  intersected; incompatible ranges fail the install with `range-conflict`.
- Disabling a plugin that another enabled plugin depends on is refused, and
  uninstalling leaves orphaned dependencies behind until `claude plugin prune`.

**Bundle plugins**: a manifest may consist of just `name`, `version` and
`dependencies`. Installing it pulls in the whole curated set — a good way to offer a
one-command install of the skills a given project type needs.

A skill that depends on another skill should say so in its `SKILL.md` body (name the
skill and the plugin it comes from), because the dependency array alone does not tell
the reader why it is there.

## Validation

Always run before committing a manifest or skill change — the `verify` skill
(`plugins/verify/`) holds the step list, and CI runs the same script:

```bash
python3 plugins/verify/scripts/verify.py --scoped   # the plugins this change touched
python3 plugins/verify/scripts/verify.py --full     # every plugin
```

It runs `claude plugin validate --strict` on the marketplace and each plugin (a warning listed in
`ACCEPTED_WARNINGS` in `verify.py`, such as the claude.ai-only refusal of `bin/`, does not fail it), the version
guard, a reference check, the server packages' typecheck and tests, every `test_*.py`, and
(full, outside CI) `claude plugin eval <plugin-name>` for a plugin with an `evals/` directory.

## Testing a change locally

Load plugins straight from the working tree — no install, no marketplace update:

```bash
claude --plugin-dir ./plugins                  # loads every plugin in the folder
claude --plugin-dir ./plugins/<plugin-name>    # a single plugin
```

A local copy satisfies another local plugin's dependency entry, and version
constraints are not checked against local copies, so cross-plugin dependencies can be
developed together this way.

## Using these plugins while working on this repository

`.claude/skills` is a committed symlink to `../plugins`. Claude Code loads every
directory under a project's `.claude/skills/` that has a `.claude-plugin/plugin.json` as
a `<name>@skills-dir` plugin, in place, so every session started at the repository root
(each worktree included) has this repository's own skills — read live from that
checkout, picked up by `/reload-plugins`, with no install and no version bump. A new
plugin under `plugins/` is picked up automatically.

- It loads only once the workspace is trusted. Trust is keyed on the main checkout, so
  accept the trust dialog once there (or set `hasTrustDialogAccepted` for that path in
  `~/.claude.json`); `claude -p` and SDK sessions never show the dialog.
- An installed marketplace plugin with the same manifest name wins over the
  skills-dir copy. Keep `<name>@kedrzu-skills` disabled in this project, and expect a
  `Not loaded` row when a plugin shares its name with one from another marketplace.
- Do not register this checkout with `claude plugin marketplace add .`: marketplaces
  are recorded per user by name, so it would repoint `kedrzu-skills` in every project
  at this working copy.

## Publishing

There is no push-style publish step for this marketplace: **the git repository is the
distribution channel**. Consumers add `kedrzu/skills` once, and a push to `main`
becomes available to them the next time their marketplace refreshes (an explicit
`claude plugin marketplace update kedrzu-skills`, an install that names the
marketplace, or auto-update if they enabled it — it is off by default for third-party
marketplaces).

A user only receives a changed plugin when its `version` in `plugin.json` is bumped,
because the version is the cache key. **Never change a plugin's skills without
bumping its version.**

Other distribution routes, for reference:

- **claude.ai sync** — plugins enabled on a claude.ai account load in every session as
  `<name>@synced`, including cloud sessions, with no marketplace install. Uploading is
  done on claude.ai, not from this repo. A plugin distributed that way cannot ship a
  top-level `bin/` directory.
- **Community marketplace** (`claude-community`) — submission and review via
  platform.claude.com/plugins/submit; approved plugins are pinned to a commit SHA that
  CI bumps as this repository gets new commits. Not needed for private use.
- The official `claude-plugins-official` marketplace is curated by Anthropic; there is
  no application process.

## Releases and CI

`.github/workflows/validate.yml` runs on every push and pull request:

1. **verify** — `verify.py --full` (see "Validation") against the PR's base, or the previous
   `main` on a push. Needs no API key; the CLI is installed from npm. Its version guard fails
   the build when files under `plugins/<name>/` changed without a bump to that plugin's
   `version`; a new plugin with no previous manifest is allowed through. This is the safety net
   for the rule above: content that ships without a version bump silently never reaches
   consumers.
2. **tag** — on `main` only, creates and pushes a `<plugin-name>--v<version>` tag for
   any plugin whose current manifest version has no tag yet.

Tags matter because dependency version constraints resolve against them. Bumping
`version` in `plugin.json` and merging to `main` is therefore the whole release
process. To tag by hand instead, run `claude plugin tag ./plugins/<plugin-name> --push`.

## How an update reaches a consumer

There is no daemon and no continuous polling. A machine picks up a new version when:

- **Session start**, for marketplaces with auto-update enabled: Claude Code checks in
  the background after startup, with a random delay of up to ten minutes, then shows
  `Plugins changed. Run /reload-plugins to activate.` The running session keeps the
  version it launched with. Auto-update is **off by default** for third-party
  marketplaces like this one. A consumer turns it on either in `/plugin` →
  **Marketplaces**, or declaratively with `"autoUpdate": true` on the
  `extraKnownMarketplaces` entry in any settings file, which then takes precedence
  over the interactive toggle. The README documents both.
- **An explicit refresh**: `claude plugin marketplace update kedrzu-skills`, or any
  `claude plugin install <name>@kedrzu-skills`, which refreshes the marketplace first
  even when auto-update is off.

Scope, not the repository, decides where a plugin is active. A user-scope install
makes it available in every project on that machine, and the cache at
`~/.claude/plugins/cache/` is shared, so one update covers every workspace at once.
Project scope writes the plugin into that repository's `.claude/settings.json`;
collaborators still run `claude plugin install` themselves for an external source.
Each version gets its own cache directory, and the previous one is swept about 14 days
later so sessions still running on it don't break.
