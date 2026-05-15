from pydantic import BaseModel, EmailStr, Field
from typing import Optional


class ConvertRequest(BaseModel):
    full_name: str = Field(..., min_length=2)
    email: EmailStr
    module_link: str = Field(..., min_length=10)
    surname: str = Field(..., min_length=1)
    orcid: Optional[str] = ""


class ConvertResponse(BaseModel):
    module_id: str
    zip_filename: str
    download_url: str
    message: str
