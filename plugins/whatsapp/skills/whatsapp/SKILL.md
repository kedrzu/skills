---
name: whatsapp
description: Read the user's WhatsApp chats and the files sent in them, from the WhatsApp desktop app on this Mac (read-only). Use whenever the user asks what someone wrote or sent on WhatsApp, or wants a message or attachment found there.
---

# WhatsApp — reading local chats

WhatsApp has no API for a personal account, and none is needed: the macOS desktop app keeps
the whole history in a plain SQLite database, and the `whatsapp` CLI (`@nzyme/whatsapp-cli`) reads it
read-only. It runs through `npx` and needs Node 22.13 or newer.

```bash
WA="npx -y @nzyme/whatsapp-cli@latest"
$WA chats [QUERY]                                    # find a chat: name, kind, message count, JID
$WA messages --chat "Anna" --since 2026-10-01       # read a conversation, oldest first
$WA messages --grep "faktura" [--chat …] [-n 50]     # search, across all chats without --chat
$WA messages --chat "Anna" --json                   # one JSON object a line (id, time, sender…), for scripts
$WA media --chat "Anna" --kind document             # attachments with their paths on disk
$WA media --chat "Anna" --since 2026-09-01 --copy ~/Downloads/wa   # copy them out, named by date
```

`--chat` takes a name fragment (case- and accent-insensitive), a JID or a phone number. A JID
(anything with `@`) matches only the chat with exactly that JID, none when it is gone. When it
matches no chat the CLI exits 2; when it matches several it lists them on stderr and exits 3: pick
the right one, or ask the user if the names don't settle it. Exit 1 is a bad argument or an
unreadable database, with the reason on stderr. `messages` returns the **last** `-n` messages in the range
(200 by default), so narrow with `--since`/`--until` rather than raising `-n`.

Read only what the question needs. Everything printed stays in the session transcript,
including other people's messages, so prefer a date range or `--grep` over dumping a whole
chat.

## Files

A downloaded attachment is an ordinary file, and the path is printed next to the message.
Read it in place, or `--copy` it out, which restores a document's original name. `not
downloaded` means the app never fetched it on this Mac. The CDN copy is encrypted and expires,
so the fix is for the user to open the chat in WhatsApp and download the file, then rerun.

## Beyond the CLI

For anything the CLI doesn't answer (counts, who wrote most, starred messages), query the
database directly:

- Database: `~/Library/Group Containers/group.net.whatsapp.WhatsApp.shared/ChatStorage.sqlite`.
  Open it with `sqlite3 "file:…?mode=ro"`. Never use `immutable=1`, because that skips the WAL
  and with it the latest messages.
- `ZWACHATSESSION`: chats. `ZPARTNERNAME`, `ZCONTACTJID`, and `ZSESSIONTYPE` (0 dm, 1 group,
  3 status, 4 community).
- `ZWAMESSAGE`: `ZCHATSESSION` → chat, `ZTEXT`, `ZISFROMME`, `ZMESSAGETYPE` (0 text, 1 image,
  2 video, 3 audio, 4 contact, 5 location, 6 system, 8 document — `ZTEXT` is then the file
  name, 14 deleted, 15 sticker), `ZGROUPMEMBER` → `ZWAGROUPMEMBER.ZCONTACTNAME` (the sender
  in groups), `ZMEDIAITEM` → `ZWAMEDIAITEM`, `ZSTARRED`.
- `ZMESSAGEDATE` counts seconds from 2001-01-01. Add `978307200` for Unix time.
- `ZWAMEDIAITEM.ZMEDIALOCALPATH` is relative to `Message/` next to the database. NULL means not
  downloaded.
- `ZWAMESSAGE.ZPUSHNAME` is an opaque blob, not a name. Push names are in `ZWAPROFILEPUSHNAME`.

## When it does not work

| Symptom | Cause |
|---|---|
| `No WhatsApp database` | The desktop app is not installed or never logged in on this Mac. The phone's history is not reachable from here. |
| `authorization denied` | macOS blocks the terminal from other apps' data. The user grants Full Disk Access to the terminal app in System Settings → Privacy & Security. |
| A chat or old messages missing | The desktop app only holds what it synced when it was linked. |
| `needs node:sqlite, in Node 22.13 or newer` | The Node on `PATH` is too old. The user installs Node 22.13 or newer. |
| A request to send or reply | Not possible here. The unofficial linked-device bridges risk a ban of the account, so tell the user rather than reaching for one. |
