"""Data models for investment scraper"""
from pydantic import BaseModel, Field
from typing import List
from dataclasses import dataclass


class InvestmentRelationship(BaseModel):
    """Schema for investor-investee relationship extracted from article"""
    investor_name: List[str] = Field(description="List of investor or VC firm names")
    investee_name: str = Field(description="Name of the startup or company receiving investment")
    article_link: str = Field(default="", description="URL of the source article")


class InvestmentRelationships(BaseModel):
    """Schema for list of investment relationships"""
    relationships: List[InvestmentRelationship] = Field(
        default_factory=list,
        description="List of all investor-investee relationships found"
    )


@dataclass
class EnrichedRelationship:
    """Enriched relationship with LinkedIn URLs"""
    investor_name: List[str]
    investor_linkedin_url: List[str]
    investee_name: str
    investee_linkedin_url: str
    article_link: str
    
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization"""
        return {
            "investor_name": self.investor_name,
            "investor_linkedin_url": self.investor_linkedin_url,
            "investee_name": self.investee_name,
            "investee_linkedin_url": self.investee_linkedin_url,
            "article_link": self.article_link
        }


@dataclass
class Article:
    """Article data structure"""
    title: str = ""
    link: str = ""
    summary: str = ""
    content: str = ""
    pub_date: str = ""
    hash: str = ""
    
    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            "title": self.title,
            "link": self.link,
            "summary": self.summary,
            "content": self.content,
            "pub_date": self.pub_date,
            "hash": self.hash
        }