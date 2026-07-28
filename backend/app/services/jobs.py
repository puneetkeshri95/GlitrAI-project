from uuid import UUID

from sqlalchemy.orm import Session

from app.models.job import Job


class JobNotFoundError(RuntimeError):
    pass


def create_job(
    db: Session,
    product_name: str,
    product_description: str,
    uploaded_image_path: str | None,
) -> Job:
    job = Job(
        product_name=product_name,
        product_description=product_description,
        uploaded_image_path=uploaded_image_path,
        status="pending",
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def update_job_processing(db: Session, job: Job) -> Job:
    job.status = "processing"
    db.commit()
    db.refresh(job)
    return job


def complete_job(db: Session, job: Job, generated_prompt: str, generated_image_url: str) -> Job:
    job.generated_prompt = generated_prompt
    job.generated_image_url = generated_image_url
    job.status = "completed"
    db.commit()
    db.refresh(job)
    return job


def fail_job(db: Session, job: Job) -> Job:
    job.status = "failed"
    db.commit()
    db.refresh(job)
    return job


def get_job_by_id(db: Session, job_id: UUID) -> Job:
    job = db.get(Job, job_id)
    if job is None:
        raise JobNotFoundError
    return job


def get_all_jobs(db: Session) -> list[Job]:
    return db.query(Job).order_by(Job.created_at.desc()).all()


def delete_job_by_id(db: Session, job_id: UUID) -> None:
    job = db.get(Job, job_id)
    if job is None:
        raise JobNotFoundError
    db.delete(job)
    db.commit()

