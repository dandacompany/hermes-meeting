from unittest.mock import patch

from hermes_meeting.doctor import DoctorResult, run_doctor


def test_doctor_pass_all_when_compat_ok():
    fake_status = _make_compat_status(
        compatible=True,
        native_hooks_present=False,
        hermes_version="0.13.4",
        bolt_version="1.19.0",
    )
    with patch("hermes_meeting.doctor._collect_status", return_value=fake_status):
        result = run_doctor()
    assert isinstance(result, DoctorResult)
    assert result.exit_code == 0


def test_doctor_fails_with_incompatible_hermes():
    from hermes_meeting._compat import PluginIncompatibleError

    with patch("hermes_meeting.doctor._collect_status", side_effect=PluginIncompatibleError("Hermes too old")):
        result = run_doctor()
    assert result.exit_code != 0
    assert "incompatible" in " ".join(check.message.lower() for check in result.checks)


def _make_compat_status(**kwargs):
    from hermes_meeting._compat import _CompatStatus

    defaults = dict(
        compatible=True,
        hermes_version="0.13.4",
        bolt_version="1.19.0",
        native_hooks_present=False,
        notes=[],
    )
    defaults.update(kwargs)
    return _CompatStatus(**defaults)
