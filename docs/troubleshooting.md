# Troubleshooting

## `/meeting` command does not appear

Register the `/meeting` slash command in the moderator Slack app manifest, then reinstall or refresh the Slack app in the workspace.

## Main panel does not open

Enable Slack Interactivity for the moderator app. The Block Kit buttons and modals require Slack action callbacks.

## Start button works but no participant is mentioned

Check whether the meeting was created in manual routing mode. In manual mode, use the `Next: <profile>` buttons to route each turn.

## TTS reads `[MEETING]` or `handoff:` metadata

Run `python -m hermes_meeting`. If compat fails, the `transform_tts_text` hook is not installed. Reinstall the plugin and restart the gateway.

## Meeting disappeared or stale meetings remain

Inspect `~/.hermes/state/hermes-meeting/meetings.json`. If the file is corrupted, the plugin restores one generation from `meetings.json.bak`; otherwise remove stale setup records manually after stopping the gateway.
