from pathlib import Path
from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.db.database import get_db
from app.schemas.job import JobDetailsResponse, JobListItem, JobResponse
from app.services.gemini import GeminiError, generate_image_prompt
from app.services.image import build_placeholder_image_url
from app.services.jobs import (
    JobNotFoundError,
    complete_job,
    create_job,
    delete_job_by_id,
    fail_job,
    get_all_jobs,
    get_job_by_id,
    update_job_processing,
)

router = APIRouter()
upload_directory = Path(__file__).resolve().parents[2] / "uploads"
upload_directory.mkdir(parents=True, exist_ok=True)


def save_uploaded_image(product_image: UploadFile, job_id: UUID) -> str:
    suffix = Path(product_image.filename or "reference-image").suffix.lower()
    if suffix not in {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp"}:
        suffix = ".png"
    file_name = f"{job_id}{suffix}"
    file_path = upload_directory / file_name
    return str(file_path)


def build_uploaded_image_path(file_name: str) -> str:
    return f"/uploads/{file_name}"


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "healthy"}


@router.post("/generate", response_model=JobResponse)
async def generate(
    product_name: str = Form(..., min_length=1, max_length=255),
    product_description: str = Form(..., min_length=1, max_length=5000),
    product_image: UploadFile = File(...),
    db: Session = Depends(get_db),
) -> JobResponse:
    if not product_image.content_type or not product_image.content_type.startswith("image/"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Product image must be an image file")

    image_bytes = await product_image.read()
    if not image_bytes:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Product image cannot be empty")

    try:
        job = create_job(db, product_name=product_name, product_description=product_description, uploaded_image_path=None)
        uploaded_file_path = save_uploaded_image(product_image, job.id)
        Path(uploaded_file_path).write_bytes(image_bytes)
        uploaded_image_path = build_uploaded_image_path(Path(uploaded_file_path).name)
        job.uploaded_image_path = uploaded_image_path
        db.commit()
        db.refresh(job)

        update_job_processing(db, job)
    except SQLAlchemyError:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Database is unavailable")

    try:
        generated_prompt = await generate_image_prompt(
            product_name=product_name,
            product_description=product_description,
            image_bytes=image_bytes,
            mime_type=product_image.content_type,
        )
        generated_image_url = build_placeholder_image_url(product_name)
        complete_job(db, job, generated_prompt=generated_prompt, generated_image_url=generated_image_url)
    except GeminiError:
        generated_image_url = build_placeholder_image_url(product_name)
        try:
            complete_job(
                db,
                job,
                generated_prompt=(
                    f"Create a clean product image for {product_name}. "
                    f"Use the description: {product_description}."
                ),
                generated_image_url=generated_image_url,
            )
        except SQLAlchemyError:
            raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Database is unavailable")
    except SQLAlchemyError:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Database is unavailable")
    except Exception:
        try:
            fail_job(db, job)
        except SQLAlchemyError:
            pass
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to process job")

    return JobResponse(job_id=job.id, status=job.status)


@router.get("/jobs", response_model=list[JobListItem])
def list_jobs(db: Session = Depends(get_db)) -> list[JobListItem]:
    try:
        jobs = get_all_jobs(db)
    except SQLAlchemyError:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Database is unavailable")
    return [
        JobListItem(job_id=job.id, product_name=job.product_name, status=job.status)
        for job in jobs
    ]


@router.get("/jobs/{job_id}", response_model=JobDetailsResponse)
def get_job(job_id: UUID, db: Session = Depends(get_db)) -> JobDetailsResponse:
    try:
        job = get_job_by_id(db, job_id)
    except JobNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")
    except SQLAlchemyError:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Database is unavailable")
    return JobDetailsResponse(
        job_id=job.id,
        status=job.status,
        product_name=job.product_name,
        product_description=job.product_description,
        uploaded_image_path=job.uploaded_image_path,
        generated_prompt=job.generated_prompt,
        generated_image_url=job.generated_image_url,
    )


@router.delete("/jobs/{job_id}")
def delete_job(job_id: UUID, db: Session = Depends(get_db)) -> dict[str, str]:
    try:
        delete_job_by_id(db, job_id)
    except JobNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")
    except SQLAlchemyError:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Database is unavailable")
    return {"message": "Job deleted successfully"}
