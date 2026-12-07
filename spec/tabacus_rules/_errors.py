class RuleViolation(ValueError):
    """A `RuleViolation` explains why Tabacus rejected a record or change.

    - A record checks its own fields when it is created. For example,
      a payment requires two different people as sender and recipient.
    - A Circle checks rules that depend on its membership and records.
      For example, both people in a payment must belong to that Circle.
    - The error message identifies the rule that failed.
    - If `circle.with_change` raises this error, the Circle keeps its prior records
      and edit history.
    """
