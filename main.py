from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from sqlalchemy import or_
from database import engine, SessionLocal
import models
import schemas

models.Base.metadata.create_all(bind=engine)

app = FastAPI()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post("/identify", response_model=schemas.IdentifyResponse)
def identify(request: schemas.IdentifyRequest, db: Session = Depends(get_db)):

    
    matched_contacts = db.query(models.Contact).filter(
        or_(
            models.Contact.email == request.email,
            models.Contact.phoneNumber == request.phoneNumber
        )
    ).all()

    
    if not matched_contacts:
        new_contact = models.Contact(
            email=request.email,
            phoneNumber=request.phoneNumber,
            linkPrecedence="primary"
        )
        db.add(new_contact)
        db.commit()
        db.refresh(new_contact)

        return {
            "contact": {
                "primaryContactId": new_contact.id,
                "emails": [request.email] if request.email else [],
                "phoneNumbers": [request.phoneNumber] if request.phoneNumber else [],
                "secondaryContactIds": []
            }
        }

    
    contact_ids = set()
    for contact in matched_contacts:
        if contact.linkPrecedence == "primary":
            contact_ids.add(contact.id)
        else:
            contact_ids.add(contact.linkedId)

    all_related = db.query(models.Contact).filter(
        or_(
            models.Contact.id.in_(contact_ids),
            models.Contact.linkedId.in_(contact_ids)
        )
    ).all()

    
    primaries = [c for c in all_related if c.linkPrecedence == "primary"]
    primary = min(primaries, key=lambda x: x.createdAt)

    
    for p in primaries:
        if p.id != primary.id:
            p.linkPrecedence = "secondary"
            p.linkedId = primary.id

    db.commit()

    
    existing_emails = {c.email for c in all_related if c.email}
    existing_phones = {c.phoneNumber for c in all_related if c.phoneNumber}

    if (
        (request.email and request.email not in existing_emails)
        or
        (request.phoneNumber and request.phoneNumber not in existing_phones)
    ):
        new_secondary = models.Contact(
            email=request.email,
            phoneNumber=request.phoneNumber,
            linkedId=primary.id,
            linkPrecedence="secondary"
        )
        db.add(new_secondary)
        db.commit()
        db.refresh(new_secondary)

        all_related.append(new_secondary)

    
    secondary_ids = [
        c.id for c in all_related
        if c.linkPrecedence == "secondary"
    ]

    emails = list({c.email for c in all_related if c.email})
    phones = list({c.phoneNumber for c in all_related if c.phoneNumber})

    return {
        "contact": {
            "primaryContactId": primary.id,
            "emails": emails,
            "phoneNumbers": phones,
            "secondaryContactIds": secondary_ids
        }
    }