from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import models, schemas, auth, database

router = APIRouter(prefix="/api/feedback", tags=["Feedback"])

@router.post("/")
def leave_feedback(
    data: schemas.FeedbackCreate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    # Simulăm analiza sentimentelor (AI Bonus)
    score = 0.9 if "bun" in data.comentariu.lower() else 0.2
    
    new_f = models.Feedback(
        **data.model_dump(),
        student_id=current_user.id,
        sentiment_score=score
    )
    db.add(new_f)
    db.commit()
    return {"message": "Feedback salvat"}