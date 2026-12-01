from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

Activity = Literal["cafe", "restaurant", "cinema", "games", "outdoors", "arts", "sports", "live_events"]
Mood = Literal["relaxed_chat", "high_energy", "open_air", "new_experience"]


class PlannerProfileInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    display_name: str = Field(min_length=1, max_length=80)
    city: str = Field(default="", max_length=80)
    interests: list[Activity] = Field(default_factory=list, max_length=8)
    favorite_activities: list[Activity] = Field(default_factory=list, max_length=3)
    moods: list[Mood] = Field(default_factory=list, max_length=4)
    avoided_activities: list[Activity] = Field(default_factory=list, max_length=8)
    typical_budget_toman: int | None = Field(default=None, strict=True, ge=0, le=9_007_199_254_740_991)

    @field_validator("interests", "favorite_activities", "moods", "avoided_activities")
    @classmethod
    def unique_choices(cls, values: list[str]) -> list[str]:
        return list(dict.fromkeys(values))

    @model_validator(mode="after")
    def validate_activity_preferences(self):
        interests = set(self.interests)
        if not interests.issuperset(self.favorite_activities):
            raise ValueError("Favorite activities must be selected interests")
        if interests.intersection(self.avoided_activities):
            raise ValueError("Interests and avoided activities cannot overlap")
        return self


class PlannerProfile(PlannerProfileInput):
    display_name: str = Field(default="", max_length=80)
    completed: bool = False
