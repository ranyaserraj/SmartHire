from typing import List, Optional, Union, Any

from pydantic import BaseModel, Field, field_validator


class InterviewPrepRequest(BaseModel):
    cv_id: int
    num_questions: int = Field(default=3, ge=1, le=20)  # 3 questions = ~35-40s (optimal vitesse/qualité)
    experience_level: str = Field(
        default="intermediaire", description="junior | intermediaire | senior"
    )


class InterviewQuestion(BaseModel):
    skill: str
    question: str
    difficulty: str
    tips: Optional[str] = None
    key_points: List[str] = []
    
    @field_validator('skill', 'question', 'difficulty', 'tips', mode='before')
    @classmethod
    def convert_to_string(cls, v):
        """Convertir en string si c'est une liste ou autre"""
        if v is None:
            return None
        if isinstance(v, list):
            return " ".join(str(item) for item in v) if v else ""
        return str(v) if v else ""
    
    @field_validator('key_points', mode='before')
    @classmethod
    def ensure_list(cls, v):
        """S'assurer que c'est une liste"""
        if v is None:
            return []
        if isinstance(v, str):
            return [v] if v else []
        if isinstance(v, list):
            return [str(item) for item in v]
        return [str(v)]


class InterviewPrepResponse(BaseModel):
    candidate_summary: str
    focus_areas: List[str]
    questions: List[InterviewQuestion]
    
    @field_validator('candidate_summary', mode='before')
    @classmethod
    def convert_summary_to_string(cls, v):
        """Convertir en string si nécessaire"""
        if isinstance(v, list):
            return " ".join(str(item) for item in v) if v else "Résumé non disponible"
        return str(v) if v else "Résumé non disponible"
    
    @field_validator('focus_areas', mode='before')
    @classmethod
    def ensure_focus_areas_list(cls, v):
        """S'assurer que c'est une liste"""
        if v is None:
            return []
        if isinstance(v, str):
            return [v] if v else []
        if isinstance(v, list):
            return [str(item) for item in v]
        return [str(v)]

    class Config:
        from_attributes = True


