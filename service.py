from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    avatar_url: str = raw_data.avatar_url
    bio: str = raw_data.bio
    occupation: str = raw_data.occupation
    education: str = raw_data.education
    location_city: str = raw_data.location_city
    location_lat: float = raw_data.location_lat
    location_lng: float = raw_data.location_lng
    languages: str = raw_data.languages
    availability_slots: str = raw_data.availability_slots
    portfolio_links: str = raw_data.portfolio_links
    certificate_urls: str = raw_data.certificate_urls
    credits_balance: Union[int, float] = raw_data.credits_balance
    is_verified: Union[int, float] = raw_data.is_verified
    trust_score: float = raw_data.trust_score
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "bio": bio,
        "user_id": user_id,
        "education": education,
        "full_name": full_name,
        "languages": languages,
        "avatar_url": avatar_url,
        "occupation": occupation,
        "is_verified": is_verified,
        "trust_score": trust_score,
        "location_lat": location_lat,
        "location_lng": location_lng,
        "created_at_dt": created_at_dt,
        "location_city": location_city,
        "updated_at_dt": updated_at_dt,
        "credits_balance": credits_balance,
        "portfolio_links": portfolio_links,
        "certificate_urls": certificate_urls,
        "availability_slots": availability_slots,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_credit_transactions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCreditTransactionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    session_id: Union[int, float] = raw_data.session_id
    type: str = raw_data.type
    amount: Union[int, float] = raw_data.amount
    description: str = raw_data.description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.CreditTransactions)
    query = query.filter(and_(models.CreditTransactions.id == id))
    credit_transactions_edited_record = query.first()

    if credit_transactions_edited_record:
        for key, value in {
            "id": id,
            "type": type,
            "amount": amount,
            "user_id": user_id,
            "session_id": session_id,
            "description": description,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(credit_transactions_edited_record, key, value)

        db.commit()

        db.refresh(credit_transactions_edited_record)

        credit_transactions_edited_record = (
            credit_transactions_edited_record.to_dict()
            if hasattr(credit_transactions_edited_record, "to_dict")
            else vars(credit_transactions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "credit_transactions_edited_record": credit_transactions_edited_record
        },
    }
    return res


async def delete_listings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Listings)
    query = query.filter(and_(models.Listings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        listings_deleted = record_to_delete.to_dict()
    else:
        listings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"listings_deleted": listings_deleted},
    }
    return res


async def delete_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Messages)
    query = query.filter(and_(models.Messages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        messages_deleted = record_to_delete.to_dict()
    else:
        messages_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_deleted": messages_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """ceZ86oGXz6NXfRV4FDjWJgD9CJXOR-m7sAXpFzJnSkk="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    avatar_url: str = raw_data.avatar_url
    bio: str = raw_data.bio
    occupation: str = raw_data.occupation
    education: str = raw_data.education
    location_city: str = raw_data.location_city
    location_lat: float = raw_data.location_lat
    location_lng: float = raw_data.location_lng
    languages: str = raw_data.languages
    availability_slots: str = raw_data.availability_slots
    portfolio_links: str = raw_data.portfolio_links
    certificate_urls: str = raw_data.certificate_urls
    credits_balance: Union[int, float] = raw_data.credits_balance
    is_verified: Union[int, float] = raw_data.is_verified
    trust_score: float = raw_data.trust_score
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "bio": bio,
            "user_id": user_id,
            "education": education,
            "full_name": full_name,
            "languages": languages,
            "avatar_url": avatar_url,
            "occupation": occupation,
            "is_verified": is_verified,
            "trust_score": trust_score,
            "location_lat": location_lat,
            "location_lng": location_lng,
            "created_at_dt": created_at_dt,
            "location_city": location_city,
            "updated_at_dt": updated_at_dt,
            "credits_balance": credits_balance,
            "portfolio_links": portfolio_links,
            "certificate_urls": certificate_urls,
            "availability_slots": availability_slots,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def delete_credit_transactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CreditTransactions)
    query = query.filter(and_(models.CreditTransactions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        credit_transactions_deleted = record_to_delete.to_dict()
    else:
        credit_transactions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"credit_transactions_deleted": credit_transactions_deleted},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJoYWNraW5nbW9uazE3QGdtYWlsLmNvbSIsICJ1c2VyX2lkIjogIjdjYjBmZWM3OGRmZjRhZjNhNGIxOGQ4NDZjMzBkMGVlIiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIkhhY2tpbmdNb25rIiwgInNpZ251cF9xdWVzdGlvbiI6IDMsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzg0NjIwNzY1LCAiZXhwaXJ5X3RpbWUiOiAxNzg0NjIwNzY1fY8ZyosfNhOFpHBx__3Fczjqi-ym5ALAJND2QRuOtzy9EefwmksUzwg3ghoxdKc5Jso3IN1EKcgvoplrnSGoCAA",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_56832de2d1874c6f8795837723c2c08c",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """ceZ86oGXz6NXfRV4FDjWJgD9CJXOR-m7sAXpFzJnSkk=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def get_messages(
    request: Request,
    db: Session,
):

    query = db.query(models.Messages)

    messages_all = query.all()
    messages_all = (
        [new_data.to_dict() for new_data in messages_all]
        if messages_all
        else messages_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_all": messages_all},
    }
    return res


async def get_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Messages)
    query = query.filter(and_(models.Messages.id == id))

    messages_one = query.first()

    messages_one = (
        (
            messages_one.to_dict()
            if hasattr(messages_one, "to_dict")
            else vars(messages_one)
        )
        if messages_one
        else messages_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_one": messages_one},
    }
    return res


async def post_messages(
    request: Request,
    db: Session,
    raw_data: schemas.PostMessages,
):
    sender_id: Union[int, float] = raw_data.sender_id
    recipient_id: Union[int, float] = raw_data.recipient_id
    session_id: Union[int, float] = raw_data.session_id
    content: str = raw_data.content
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "content": content,
        "is_read": is_read,
        "sender_id": sender_id,
        "session_id": session_id,
        "recipient_id": recipient_id,
        "created_at_dt": created_at_dt,
    }
    new_messages = models.Messages(**record_to_be_added)
    db.add(new_messages)
    db.commit()
    db.refresh(new_messages)
    messages_inserted_record = new_messages.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_inserted_record": messages_inserted_record},
    }
    return res


async def put_messages_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMessagesId,
):
    id: str = raw_data.id
    sender_id: Union[int, float] = raw_data.sender_id
    recipient_id: Union[int, float] = raw_data.recipient_id
    session_id: Union[int, float] = raw_data.session_id
    content: str = raw_data.content
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Messages)
    query = query.filter(and_(models.Messages.id == id))
    messages_edited_record = query.first()

    if messages_edited_record:
        for key, value in {
            "id": id,
            "content": content,
            "is_read": is_read,
            "sender_id": sender_id,
            "session_id": session_id,
            "recipient_id": recipient_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(messages_edited_record, key, value)

        db.commit()

        db.refresh(messages_edited_record)

        messages_edited_record = (
            messages_edited_record.to_dict()
            if hasattr(messages_edited_record, "to_dict")
            else vars(messages_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_edited_record": messages_edited_record},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """ceZ86oGXz6NXfRV4FDjWJgD9CJXOR-m7sAXpFzJnSkk="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_credit_transactions(
    request: Request,
    db: Session,
):

    query = db.query(models.CreditTransactions)

    credit_transactions_all = query.all()
    credit_transactions_all = (
        [new_data.to_dict() for new_data in credit_transactions_all]
        if credit_transactions_all
        else credit_transactions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"credit_transactions_all": credit_transactions_all},
    }
    return res


async def get_credit_transactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CreditTransactions)
    query = query.filter(and_(models.CreditTransactions.id == id))

    credit_transactions_one = query.first()

    credit_transactions_one = (
        (
            credit_transactions_one.to_dict()
            if hasattr(credit_transactions_one, "to_dict")
            else vars(credit_transactions_one)
        )
        if credit_transactions_one
        else credit_transactions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"credit_transactions_one": credit_transactions_one},
    }
    return res


async def get_listings(
    request: Request,
    db: Session,
):

    query = db.query(models.Listings)

    listings_all = query.all()
    listings_all = (
        [new_data.to_dict() for new_data in listings_all]
        if listings_all
        else listings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"listings_all": listings_all},
    }
    return res


async def get_listings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Listings)
    query = query.filter(and_(models.Listings.id == id))

    listings_one = query.first()

    listings_one = (
        (
            listings_one.to_dict()
            if hasattr(listings_one, "to_dict")
            else vars(listings_one)
        )
        if listings_one
        else listings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"listings_one": listings_one},
    }
    return res


async def post_listings(
    request: Request,
    db: Session,
    raw_data: schemas.PostListings,
):
    teacher_id: Union[int, float] = raw_data.teacher_id
    title: str = raw_data.title
    category: str = raw_data.category
    description: str = raw_data.description
    proficiency_level: str = raw_data.proficiency_level
    format: str = raw_data.format
    session_duration_mins: Union[int, float] = raw_data.session_duration_mins
    credit_cost: Union[int, float] = raw_data.credit_cost
    max_learners: Union[int, float] = raw_data.max_learners
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "format": format,
        "category": category,
        "is_active": is_active,
        "teacher_id": teacher_id,
        "credit_cost": credit_cost,
        "description": description,
        "max_learners": max_learners,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "proficiency_level": proficiency_level,
        "session_duration_mins": session_duration_mins,
    }
    new_listings = models.Listings(**record_to_be_added)
    db.add(new_listings)
    db.commit()
    db.refresh(new_listings)
    listings_inserted_record = new_listings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"listings_inserted_record": listings_inserted_record},
    }
    return res


async def put_listings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutListingsId,
):
    id: str = raw_data.id
    teacher_id: Union[int, float] = raw_data.teacher_id
    title: str = raw_data.title
    category: str = raw_data.category
    description: str = raw_data.description
    proficiency_level: str = raw_data.proficiency_level
    format: str = raw_data.format
    session_duration_mins: Union[int, float] = raw_data.session_duration_mins
    credit_cost: Union[int, float] = raw_data.credit_cost
    max_learners: Union[int, float] = raw_data.max_learners
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Listings)
    query = query.filter(and_(models.Listings.id == id))
    listings_edited_record = query.first()

    if listings_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "format": format,
            "category": category,
            "is_active": is_active,
            "teacher_id": teacher_id,
            "credit_cost": credit_cost,
            "description": description,
            "max_learners": max_learners,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "proficiency_level": proficiency_level,
            "session_duration_mins": session_duration_mins,
        }.items():
            setattr(listings_edited_record, key, value)

        db.commit()

        db.refresh(listings_edited_record)

        listings_edited_record = (
            listings_edited_record.to_dict()
            if hasattr(listings_edited_record, "to_dict")
            else vars(listings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"listings_edited_record": listings_edited_record},
    }
    return res


async def post_credit_transactions(
    request: Request,
    db: Session,
    raw_data: schemas.PostCreditTransactions,
):
    user_id: Union[int, float] = raw_data.user_id
    session_id: Union[int, float] = raw_data.session_id
    type: str = raw_data.type
    amount: Union[int, float] = raw_data.amount
    description: str = raw_data.description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "type": type,
        "amount": amount,
        "user_id": user_id,
        "session_id": session_id,
        "description": description,
        "created_at_dt": created_at_dt,
    }
    new_credit_transactions = models.CreditTransactions(**record_to_be_added)
    db.add(new_credit_transactions)
    db.commit()
    db.refresh(new_credit_transactions)
    credit_transactions_inserted_record = new_credit_transactions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "credit_transactions_inserted_record": credit_transactions_inserted_record
        },
    }
    return res


async def get_reviews(
    request: Request,
    db: Session,
):

    query = db.query(models.Reviews)

    reviews_all = query.all()
    reviews_all = (
        [new_data.to_dict() for new_data in reviews_all] if reviews_all else reviews_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_all": reviews_all},
    }
    return res


async def get_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))

    reviews_one = query.first()

    reviews_one = (
        (
            reviews_one.to_dict()
            if hasattr(reviews_one, "to_dict")
            else vars(reviews_one)
        )
        if reviews_one
        else reviews_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_one": reviews_one},
    }
    return res


async def post_reviews(
    request: Request,
    db: Session,
    raw_data: schemas.PostReviews,
):
    session_id: Union[int, float] = raw_data.session_id
    reviewer_id: Union[int, float] = raw_data.reviewer_id
    subject_id: Union[int, float] = raw_data.subject_id
    rating: Union[int, float] = raw_data.rating
    comment: str = raw_data.comment
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "rating": rating,
        "comment": comment,
        "session_id": session_id,
        "subject_id": subject_id,
        "reviewer_id": reviewer_id,
        "created_at_dt": created_at_dt,
    }
    new_reviews = models.Reviews(**record_to_be_added)
    db.add(new_reviews)
    db.commit()
    db.refresh(new_reviews)
    reviews_inserted_record = new_reviews.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_inserted_record": reviews_inserted_record},
    }
    return res


async def put_reviews_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReviewsId,
):
    id: str = raw_data.id
    session_id: Union[int, float] = raw_data.session_id
    reviewer_id: Union[int, float] = raw_data.reviewer_id
    subject_id: Union[int, float] = raw_data.subject_id
    rating: Union[int, float] = raw_data.rating
    comment: str = raw_data.comment
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))
    reviews_edited_record = query.first()

    if reviews_edited_record:
        for key, value in {
            "id": id,
            "rating": rating,
            "comment": comment,
            "session_id": session_id,
            "subject_id": subject_id,
            "reviewer_id": reviewer_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(reviews_edited_record, key, value)

        db.commit()

        db.refresh(reviews_edited_record)

        reviews_edited_record = (
            reviews_edited_record.to_dict()
            if hasattr(reviews_edited_record, "to_dict")
            else vars(reviews_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_edited_record": reviews_edited_record},
    }
    return res


async def delete_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        reviews_deleted = record_to_delete.to_dict()
    else:
        reviews_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_deleted": reviews_deleted},
    }
    return res


async def get_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.Sessions)

    sessions_all = query.all()
    sessions_all = (
        [new_data.to_dict() for new_data in sessions_all]
        if sessions_all
        else sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_all": sessions_all},
    }
    return res


async def get_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Sessions)
    query = query.filter(and_(models.Sessions.id == id))

    sessions_one = query.first()

    sessions_one = (
        (
            sessions_one.to_dict()
            if hasattr(sessions_one, "to_dict")
            else vars(sessions_one)
        )
        if sessions_one
        else sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_one": sessions_one},
    }
    return res


async def post_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostSessions,
):
    listing_id: Union[int, float] = raw_data.listing_id
    teacher_id: Union[int, float] = raw_data.teacher_id
    learner_id: Union[int, float] = raw_data.learner_id
    scheduled_at_dt: str = convert_to_datetime(raw_data.scheduled_at_dt)
    status: str = raw_data.status
    credits_escrowed: Union[int, float] = raw_data.credits_escrowed
    teacher_confirmed: Union[int, float] = raw_data.teacher_confirmed
    learner_confirmed: Union[int, float] = raw_data.learner_confirmed
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "learner_id": learner_id,
        "listing_id": listing_id,
        "teacher_id": teacher_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "scheduled_at_dt": scheduled_at_dt,
        "credits_escrowed": credits_escrowed,
        "learner_confirmed": learner_confirmed,
        "teacher_confirmed": teacher_confirmed,
    }
    new_sessions = models.Sessions(**record_to_be_added)
    db.add(new_sessions)
    db.commit()
    db.refresh(new_sessions)
    sessions_inserted_record = new_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_inserted_record": sessions_inserted_record},
    }
    return res


async def put_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSessionsId,
):
    id: str = raw_data.id
    listing_id: Union[int, float] = raw_data.listing_id
    teacher_id: Union[int, float] = raw_data.teacher_id
    learner_id: Union[int, float] = raw_data.learner_id
    scheduled_at_dt: str = convert_to_datetime(raw_data.scheduled_at_dt)
    status: str = raw_data.status
    credits_escrowed: Union[int, float] = raw_data.credits_escrowed
    teacher_confirmed: Union[int, float] = raw_data.teacher_confirmed
    learner_confirmed: Union[int, float] = raw_data.learner_confirmed
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Sessions)
    query = query.filter(and_(models.Sessions.id == id))
    sessions_edited_record = query.first()

    if sessions_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "learner_id": learner_id,
            "listing_id": listing_id,
            "teacher_id": teacher_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "scheduled_at_dt": scheduled_at_dt,
            "credits_escrowed": credits_escrowed,
            "learner_confirmed": learner_confirmed,
            "teacher_confirmed": teacher_confirmed,
        }.items():
            setattr(sessions_edited_record, key, value)

        db.commit()

        db.refresh(sessions_edited_record)

        sessions_edited_record = (
            sessions_edited_record.to_dict()
            if hasattr(sessions_edited_record, "to_dict")
            else vars(sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_edited_record": sessions_edited_record},
    }
    return res


async def delete_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Sessions)
    query = query.filter(and_(models.Sessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        sessions_deleted = record_to_delete.to_dict()
    else:
        sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_deleted": sessions_deleted},
    }
    return res
