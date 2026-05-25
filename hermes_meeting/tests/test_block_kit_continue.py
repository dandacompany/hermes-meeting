from hermes_meeting.block_kit.continue_modal import build_continue_modal


def test_continue_modal_structure():
    view = build_continue_modal(channel_id="C1", meeting_id="M-X", lang="en")
    assert view["type"] == "modal"
    assert view["callback_id"] == "hermes_meeting_continue_input"
    assert view["private_metadata"] == "C1|M-X"
    msg_block = next(block for block in view["blocks"] if block.get("block_id") == "message")
    assert msg_block["element"]["type"] == "plain_text_input"
    assert msg_block["element"]["multiline"] is True


def test_continue_modal_korean():
    view = build_continue_modal(channel_id="C1", meeting_id="M-X", lang="ko")
    label_blob = str(view)
    assert "사용자 개입" in label_blob
