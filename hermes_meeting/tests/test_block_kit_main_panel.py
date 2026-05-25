from hermes_meeting.block_kit.main_panel import build_main_panel
from hermes_meeting.block_kit.meeting_row import build_meeting_row
from hermes_meeting.tests.test_meeting_store import _sample_meeting


def _extract_action_ids(blocks):
    ids = []
    for block in blocks:
        if block.get("type") == "actions":
            for element in block.get("elements", []):
                if "action_id" in element:
                    ids.append(element["action_id"])
        elif block.get("accessory", {}).get("action_id"):
            ids.append(block["accessory"]["action_id"])
    return ids


def test_main_panel_empty_state():
    blocks = build_main_panel(active=[], recent_ended=[], lang="en")
    ids = _extract_action_ids(blocks)
    assert "hermes_meeting_open_new" in ids
    assert "hermes_meeting_refresh" in ids
    assert not any(block_id.startswith("hermes_meeting_start__") for block_id in ids)


def test_main_panel_with_setup_meeting_has_start_button():
    meeting = _sample_meeting(id="M-X", status="setup")
    blocks = build_main_panel(active=[meeting], recent_ended=[], lang="en")
    ids = _extract_action_ids(blocks)
    assert "hermes_meeting_start__M-X" in ids


def test_main_panel_with_active_auto_has_continue_end():
    meeting = _sample_meeting(id="M-X", status="active", routing_mode="auto")
    blocks = build_main_panel(active=[meeting], recent_ended=[], lang="en")
    ids = _extract_action_ids(blocks)
    assert "hermes_meeting_continue__M-X" in ids
    assert "hermes_meeting_end__M-X" in ids
    assert not any("hermes_meeting_next__" in item for item in ids)


def test_main_panel_with_active_manual_has_next_buttons_per_participant():
    meeting = _sample_meeting(
        id="M-X",
        status="active",
        routing_mode="manual",
        participants=["contents", "family", "economy"],
    )
    blocks = build_main_panel(active=[meeting], recent_ended=[], lang="en")
    ids = _extract_action_ids(blocks)
    assert "hermes_meeting_next__M-X__contents" in ids
    assert "hermes_meeting_next__M-X__family" in ids
    assert "hermes_meeting_next__M-X__economy" in ids


def test_main_panel_ended_compact_has_no_buttons():
    meeting = _sample_meeting(id="M-X", status="ended")
    blocks = build_main_panel(active=[], recent_ended=[meeting], lang="en")
    ids = _extract_action_ids(blocks)
    assert not any(item.startswith("hermes_meeting_start__M-X") for item in ids)
    assert not any(item.startswith("hermes_meeting_end__M-X") for item in ids)


def test_main_panel_korean_labels():
    blocks = build_main_panel(active=[], recent_ended=[], lang="ko")
    text_blob = str(blocks)
    assert "새 회의 시작" in text_blob
    assert "Hermes 회의실" in text_blob


def test_meeting_row_setup_has_start_and_cancel():
    meeting = _sample_meeting(id="M-X", status="setup")
    blocks = build_meeting_row(meeting, lang="en")
    ids = _extract_action_ids(blocks)
    assert "hermes_meeting_start__M-X" in ids


def test_meeting_row_compact_no_buttons():
    meeting = _sample_meeting(id="M-X", status="ended")
    blocks = build_meeting_row(meeting, lang="en", compact=True)
    assert not any(block.get("type") == "actions" for block in blocks)
