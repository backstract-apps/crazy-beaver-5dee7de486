from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class CreditTransactions(BaseModel):
    user_id: int
    session_id: Optional[Union[int, float]]=None
    type: str
    amount: int
    description: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadCreditTransactions(BaseModel):
    user_id: int
    session_id: Optional[Union[int, float]]=None
    type: str
    amount: int
    description: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Listings(BaseModel):
    teacher_id: int
    title: str
    category: str
    description: Optional[str]=None
    proficiency_level: Optional[str]=None
    format: Optional[str]=None
    session_duration_mins: Optional[Union[int, float]]=None
    credit_cost: int
    max_learners: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadListings(BaseModel):
    teacher_id: int
    title: str
    category: str
    description: Optional[str]=None
    proficiency_level: Optional[str]=None
    format: Optional[str]=None
    session_duration_mins: Optional[Union[int, float]]=None
    credit_cost: int
    max_learners: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Messages(BaseModel):
    sender_id: int
    recipient_id: int
    session_id: Optional[Union[int, float]]=None
    content: str
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadMessages(BaseModel):
    sender_id: int
    recipient_id: int
    session_id: Optional[Union[int, float]]=None
    content: str
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    full_name: str
    avatar_url: Optional[str]=None
    bio: Optional[str]=None
    occupation: Optional[str]=None
    education: Optional[str]=None
    location_city: Optional[str]=None
    location_lat: Optional[float]=None
    location_lng: Optional[float]=None
    languages: Optional[str]=None
    availability_slots: Optional[str]=None
    portfolio_links: Optional[str]=None
    certificate_urls: Optional[str]=None
    credits_balance: Optional[Union[int, float]]=None
    is_verified: Optional[Union[int, float]]=None
    trust_score: Optional[float]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    full_name: str
    avatar_url: Optional[str]=None
    bio: Optional[str]=None
    occupation: Optional[str]=None
    education: Optional[str]=None
    location_city: Optional[str]=None
    location_lat: Optional[float]=None
    location_lng: Optional[float]=None
    languages: Optional[str]=None
    availability_slots: Optional[str]=None
    portfolio_links: Optional[str]=None
    certificate_urls: Optional[str]=None
    credits_balance: Optional[Union[int, float]]=None
    is_verified: Optional[Union[int, float]]=None
    trust_score: Optional[float]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Reviews(BaseModel):
    session_id: int
    reviewer_id: int
    subject_id: int
    rating: int
    comment: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadReviews(BaseModel):
    session_id: int
    reviewer_id: int
    subject_id: int
    rating: int
    comment: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Sessions(BaseModel):
    listing_id: int
    teacher_id: int
    learner_id: int
    scheduled_at_dt: Optional[Any]=None
    status: Optional[str]=None
    credits_escrowed: Optional[Union[int, float]]=None
    teacher_confirmed: Optional[Union[int, float]]=None
    learner_confirmed: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadSessions(BaseModel):
    listing_id: int
    teacher_id: int
    learner_id: int
    scheduled_at_dt: Optional[Any]=None
    status: Optional[str]=None
    credits_escrowed: Optional[Union[int, float]]=None
    teacher_confirmed: Optional[Union[int, float]]=None
    learner_confirmed: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    full_name: str = Field(..., max_length=100)
    avatar_url: Optional[str]=None
    bio: Optional[str]=None
    occupation: Optional[str]=None
    education: Optional[str]=None
    location_city: Optional[str]=None
    location_lat: Optional[Any]=None
    location_lng: Optional[Any]=None
    languages: Optional[str]=None
    availability_slots: Optional[str]=None
    portfolio_links: Optional[str]=None
    certificate_urls: Optional[str]=None
    credits_balance: Optional[Union[int, float]]=None
    is_verified: Optional[Union[int, float]]=None
    trust_score: Optional[Any]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCreditTransactionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    session_id: Optional[Union[int, float]]=None
    type: str = Field(..., max_length=20)
    amount: Union[int, float] = Field(...)
    description: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    full_name: str = Field(..., max_length=100)
    avatar_url: Optional[str]=None
    bio: Optional[str]=None
    occupation: Optional[str]=None
    education: Optional[str]=None
    location_city: Optional[str]=None
    location_lat: Optional[Any]=None
    location_lng: Optional[Any]=None
    languages: Optional[str]=None
    availability_slots: Optional[str]=None
    portfolio_links: Optional[str]=None
    certificate_urls: Optional[str]=None
    credits_balance: Optional[int]=None
    is_verified: Optional[int]=None
    trust_score: Optional[Any]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostMessages(BaseModel):
    sender_id: int = Field(...)
    recipient_id: int = Field(...)
    session_id: Optional[int]=None
    content: str = Field(..., max_length=100)
    is_read: Optional[int]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMessagesId(BaseModel):
    id: str = Field(..., max_length=100)
    sender_id: int = Field(...)
    recipient_id: int = Field(...)
    session_id: Optional[int]=None
    content: str = Field(..., max_length=100)
    is_read: Optional[int]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostListings(BaseModel):
    teacher_id: int = Field(...)
    title: str = Field(..., max_length=255)
    category: str = Field(..., max_length=50)
    description: Optional[str]=None
    proficiency_level: Optional[str]=None
    format: Optional[str]=None
    session_duration_mins: Optional[int]=None
    credit_cost: int = Field(...)
    max_learners: Optional[int]=None
    is_active: Optional[int]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutListingsId(BaseModel):
    id: str = Field(..., max_length=100)
    teacher_id: int = Field(...)
    title: str = Field(..., max_length=255)
    category: str = Field(..., max_length=50)
    description: Optional[str]=None
    proficiency_level: Optional[str]=None
    format: Optional[str]=None
    session_duration_mins: Optional[int]=None
    credit_cost: int = Field(...)
    max_learners: Optional[int]=None
    is_active: Optional[int]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCreditTransactions(BaseModel):
    user_id: int = Field(...)
    session_id: Optional[int]=None
    type: str = Field(..., max_length=20)
    amount: int = Field(...)
    description: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostReviews(BaseModel):
    session_id: int = Field(...)
    reviewer_id: int = Field(...)
    subject_id: int = Field(...)
    rating: int = Field(...)
    comment: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutReviewsId(BaseModel):
    id: str = Field(..., max_length=100)
    session_id: int = Field(...)
    reviewer_id: int = Field(...)
    subject_id: int = Field(...)
    rating: int = Field(...)
    comment: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSessions(BaseModel):
    listing_id: int = Field(...)
    teacher_id: int = Field(...)
    learner_id: int = Field(...)
    scheduled_at_dt: Optional[str]=None
    status: Optional[str]=None
    credits_escrowed: Optional[int]=None
    teacher_confirmed: Optional[int]=None
    learner_confirmed: Optional[int]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    listing_id: int = Field(...)
    teacher_id: int = Field(...)
    learner_id: int = Field(...)
    scheduled_at_dt: Optional[str]=None
    status: Optional[str]=None
    credits_escrowed: Optional[int]=None
    teacher_confirmed: Optional[int]=None
    learner_confirmed: Optional[int]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteListingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_listings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMessagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCreditTransactionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_credit_transactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMessagesIdQueryParams(BaseModel):
    """Query parameter validation for get_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCreditTransactionsIdQueryParams(BaseModel):
    """Query parameter validation for get_credit_transactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetListingsIdQueryParams(BaseModel):
    """Query parameter validation for get_listings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetReviewsIdQueryParams(BaseModel):
    """Query parameter validation for get_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReviewsIdQueryParams(BaseModel):
    """Query parameter validation for delete_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
