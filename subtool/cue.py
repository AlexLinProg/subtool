from dataclasses import dataclass, field


@dataclass
class Cue:
    start: int  # ms
    end: int  # ms
    text: str
    ident: str = ""
    settings: str = field(default="")  # vtt only, like "align:start"

    @property
    def duration(self):
        return self.end - self.start

    @property
    def lines(self):
        return self.text.split("\n")
