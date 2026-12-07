"""Errors raised when a value, record, or proposed change breaks a Tabacus rule."""


class RuleViolation(ValueError):
    """A financial or group rule prevented the requested value, record, or change.

    A record can reject invalid fields at construction, such as identical sender
    and recipient IDs. A Circle checks rules that depend on its ledger, such as
    whether the members belong to it. When with_change raises RuleViolation, the
    original snapshot and its history are preserved.
    """
