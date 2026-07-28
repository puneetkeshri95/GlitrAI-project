from uuid import UUID

from pydantic import BaseModel


class JobResponse(BaseModel):
    job_id: UUID
    status: str


class JobDetailsResponse(BaseModel):
    job_id: UUID
    status: str
    product_name: str
    product_description: str
    uploaded_image_path: str | None = None
    generated_prompt: str | None = None
    generated_image_url: str | None = None


class JobListItem(BaseModel):
    job_id: UUID
    product_name: str
    status: str
