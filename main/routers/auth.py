from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, or_, func
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from main.database.database import getDatabase
from main.database.models import User, City, UserCity
from main.schemas.userSchemas import UserCreate, UserResponse
from main.security.password import hashPassword


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def registerUser(userData: UserCreate, database: Session = Depends(getDatabase)):

    statement = select(User).where(
        or_(
            func.lower(User.username) == userData.username.lower(),
            func.lower(User.email) == userData.email.lower()
        )
    )

    existingUser = database.scalars(statement).first()

    if existingUser is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username or email already exists"
        )

    city = database.get(City, userData.activeCityId)

    if city is None or not city.isActive:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or inactive city"
        )

    hashedPassword = hashPassword(userData.password)

    newUser = User(
        username=userData.username,
        email=userData.email.lower(),
        passwordHash=hashedPassword,
        activeCityId=userData.activeCityId
    )

    try:
        database.add(newUser)
        database.flush()

        userCity = UserCity(
            userId=newUser.userId,
            cityId=newUser.activeCityId
        )

        database.add(userCity)
        database.commit()

    except IntegrityError as error:
        database.rollback()

        if getattr(error.orig, "pgcode", None) == "23505":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Registration conflicts with an existing record"
            ) from error

        raise

    database.refresh(newUser)

    return newUser


