# Smoke Test Checklist

Run in a fresh test Slack channel with all profile apps invited.

## Manual flow

- [ ] `/meeting` opens the ephemeral main panel
- [ ] "New meeting" button opens the modal
- [ ] Modal submits and posts setup draft card in the channel
- [ ] "Start" button in auto mode starts meeting; moderator posts `[MEETING]` block and first participant mention
- [ ] Participant replies, sends `handoff: @Manager`; moderator routes next turn automatically in auto mode
- [ ] Manual mode `Next: Contents` routes exactly one turn to Contents
- [ ] "Continue" modal injects user intervention without polluting normal mention session
- [ ] Normal `@manager` mention in the same channel is handled as a normal session
- [ ] "End" finalizes the meeting with synthesis, open questions, next actions, and `회의 종료`
- [ ] Voice mode plays MP3, TTS reads only meeting content, with no `[MEETING]`, `handoff:`, or mentions

## Diagnostics

- [ ] `python -m hermes_meeting` reports compat OK
- [ ] `hermes plugin info hermes-meeting` shows hooks registered
- [ ] `cat ~/.hermes/state/hermes-meeting/meetings.json` shows a valid record
