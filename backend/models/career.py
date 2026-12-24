from typing import List, Optional
from pydantic import BaseModel, Field


class StudyResource(BaseModel):
    name: str
    url: str


class YoutubeResource(BaseModel):
    title: str
    url: str


class Career(BaseModel):
    name: str
    description: str
    required_skills: str


class CareerSummary(Career):
    id: int
    tagline: Optional[str] = None
    has_guide: bool = False


class CareerDetail(Career):
    id: int
    tagline: Optional[str] = None
    overview: Optional[str] = None
    where_to_study: List[StudyResource] = Field(default_factory=list)
    certifications: List[str] = Field(default_factory=list)
    youtube_links: List[YoutubeResource] = Field(default_factory=list)
    future_roadmap: List[str] = Field(default_factory=list)
    improvement_tips: List[str] = Field(default_factory=list)
