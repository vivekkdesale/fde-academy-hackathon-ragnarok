"""The claim number heard on a recorded call, when a speech model drops or changes a padding zero."""
import complex_docs


def heard(monkeypatch, transcript, claim="CL-26-0003158", staff_data="data"):
    monkeypatch.setattr(complex_docs, "read", lambda path, media=False: transcript)
    return complex_docs.call_text("call.wav", claim, staff_data)


def test_one_padding_zero_dropped_is_accepted_for_the_asked_claim(monkeypatch):
    assert heard(monkeypatch, "The claim number is CL-26003158. I want to complain.")


def test_short_number_for_another_claim_is_rejected(monkeypatch):
    assert heard(monkeypatch, "The claim number is CL-26003159.") == ""


def test_short_number_is_not_repaired_without_staff_access(monkeypatch):
    assert heard(monkeypatch, "The claim number is CL-26003158.", staff_data=None) == ""


def test_two_different_short_numbers_are_rejected(monkeypatch):
    assert heard(monkeypatch, "CL-26003158 or CL-26003159.") == ""
