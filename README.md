# hermes-meeting

Slack Block Kit `/meeting` UI for Hermes multi-profile meetings.

## Install (one line)

```bash
curl -fsSL https://raw.githubusercontent.com/dandacompany/hermes-meeting/main/install.sh | bash
```

Or, via Hermes plugin manager (manual path):

```bash
hermes plugins install dandacompany/hermes-meeting
hermes plugins enable hermes-meeting
pip install -e ~/.hermes/plugins/hermes-meeting   # required so `python -m hermes_meeting` works
hermes gateway restart
```

> **Note**: `hermes plugins install` only clones the repository. The extra `pip install -e ...` line registers `hermes_meeting` as an importable Python package so the `doctor` self-check and the monkey-patch compat layer can load. The `install.sh` one-liner above handles this automatically.

After installation, restart your gateway and run `/meeting` in any Slack channel.

## What it does

- `/meeting` opens an ephemeral Block Kit panel listing active meetings and a "New meeting" button.
- New meeting modal collects title, goal, participants, turns, mode, routing, voice, and language.
- Setup draft card is posted in the channel; user clicks Start to begin.
- In auto mode the moderator routes the next participant automatically.
- In manual mode you press `Next: <profile>` in the UI for each turn.
- TTS speaks only meeting content, not `[MEETING]` blocks, `handoff:` lines, or mentions.

## Compatibility

- Hermes Agent: 0.12.0 through 0.14.x
- Python 3.11+
- Slack Bolt 1.18+
- Languages: English (default), Korean

## Diagnostics

```bash
python -m hermes_meeting
hermes plugin info hermes-meeting
```

## Uninstall

```bash
curl -fsSL https://raw.githubusercontent.com/dandacompany/hermes-meeting/main/install.sh | bash -s -- --uninstall
```

## License

MIT
