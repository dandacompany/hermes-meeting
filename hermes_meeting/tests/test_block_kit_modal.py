from hermes_meeting.block_kit.new_meeting_modal import build_new_meeting_modal
from hermes_meeting.block_kit.setup_draft_message import build_setup_draft_blocks
from hermes_meeting.tests.test_meeting_store import _sample_meeting


def test_modal_has_required_blocks_and_metadata():
    view = build_new_meeting_modal(channel_id="C0123", lang="en")
    assert view["type"] == "modal"
    assert view["callback_id"] == "hermes_meeting_new_meeting"
    assert view["private_metadata"] == "C0123"
    block_ids = {block["block_id"] for block in view["blocks"] if "block_id" in block}
    required = {"title", "goal", "participants", "turns", "mode", "routing", "voice", "language"}
    assert required.issubset(block_ids)


def test_modal_korean_labels():
    view = build_new_meeting_modal(channel_id="C0123", lang="ko")
    label_text = " ".join(block.get("label", {}).get("text", "") for block in view["blocks"])
    assert "회의 제목" in label_text
    assert "참여자" in label_text


def test_modal_routing_options_include_auto_and_manual():
    view = build_new_meeting_modal(channel_id="C0123", lang="en")
    routing_block = next(block for block in view["blocks"] if block.get("block_id") == "routing")
    values = [option["value"] for option in routing_block["element"]["options"]]
    assert "auto" in values and "manual" in values


def test_setup_draft_blocks_contain_start_and_cancel_buttons():
    meeting = _sample_meeting(id="M-X", language="en")
    blocks = build_setup_draft_blocks(meeting)
    ids = []
    for block in blocks:
        for element in block.get("elements", []) if block.get("type") == "actions" else []:
            ids.append(element.get("action_id"))
    assert "hermes_meeting_start__M-X" in ids
    assert "hermes_meeting_cancel_setup__M-X" in ids


def test_setup_draft_summary_contains_meeting_fields():
    meeting = _sample_meeting(id="M-X", title="회의주제", goal="목표X", language="en")
    blocks = build_setup_draft_blocks(meeting)
    blob = str(blocks)
    assert "회의주제" in blob
    assert "목표X" in blob
