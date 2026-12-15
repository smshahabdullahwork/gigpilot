from dataclasses import dataclass, field


@dataclass
class AlertEmail:
    """A job-alert email reduced to what the parser needs."""

    id: str
    sender: str = ""
    subject: str = ""
    text: str = ""
    html: str = ""
    links: list[str] = field(default_factory=list)
