from dataclasses import dataclass, asdict
from typing import Optional

@dataclass
class Vote:
    title_ru: str
    title_orig: Optional[str] = None
    year: Optional[str] = None
    rating: Optional[str] = None
    date: Optional[str] = None
    film_url: Optional[str] = None
    film_id: Optional[str] = None

    def to_dict(self):
        return asdict(self)
