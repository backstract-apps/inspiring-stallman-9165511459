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

    secret_key = """X91T77xCMdMVQnWcn01VKuh4B0zqtotHR8wd8axtjbo="""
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

    secret_key = """X91T77xCMdMVQnWcn01VKuh4B0zqtotHR8wd8axtjbo="""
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


async def get_settlements(
    request: Request,
    db: Session,
):

    query = db.query(models.Settlements)

    settlements_all = query.all()
    settlements_all = (
        [new_data.to_dict() for new_data in settlements_all]
        if settlements_all
        else settlements_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"settlements_all": settlements_all},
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


async def get_expenses(
    request: Request,
    db: Session,
):

    query = db.query(models.Expenses)

    expenses_all = query.all()
    expenses_all = (
        [new_data.to_dict() for new_data in expenses_all]
        if expenses_all
        else expenses_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"expenses_all": expenses_all},
    }
    return res


async def get_expenses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Expenses)
    query = query.filter(and_(models.Expenses.id == id))

    expenses_one = query.first()

    expenses_one = (
        (
            expenses_one.to_dict()
            if hasattr(expenses_one, "to_dict")
            else vars(expenses_one)
        )
        if expenses_one
        else expenses_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"expenses_one": expenses_one},
    }
    return res


async def post_expenses(
    request: Request,
    db: Session,
    raw_data: schemas.PostExpenses,
):
    user_id: Union[int, float] = raw_data.user_id
    category_id: Union[int, float] = raw_data.category_id
    paid_by_member_id: Union[int, float] = raw_data.paid_by_member_id
    title: str = raw_data.title
    amount: float = raw_data.amount
    expense_date: str = convert_to_datetime(raw_data.expense_date)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "amount": amount,
        "user_id": user_id,
        "category_id": category_id,
        "expense_date": expense_date,
        "created_at_dt": created_at_dt,
        "paid_by_member_id": paid_by_member_id,
    }
    new_expenses = models.Expenses(**record_to_be_added)
    db.add(new_expenses)
    db.commit()
    db.refresh(new_expenses)
    expenses_inserted_record = new_expenses.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"expenses_inserted_record": expenses_inserted_record},
    }
    return res


async def get_expense_categories(
    request: Request,
    db: Session,
):

    query = db.query(models.ExpenseCategories)

    expense_categories_all = query.all()
    expense_categories_all = (
        [new_data.to_dict() for new_data in expense_categories_all]
        if expense_categories_all
        else expense_categories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"expense_categories_all": expense_categories_all},
    }
    return res


async def get_members(
    request: Request,
    db: Session,
):

    query = db.query(models.Members)

    members_all = query.all()
    members_all = (
        [new_data.to_dict() for new_data in members_all] if members_all else members_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"members_all": members_all},
    }
    return res


async def get_members_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Members)
    query = query.filter(and_(models.Members.id == id))

    members_one = query.first()

    members_one = (
        (
            members_one.to_dict()
            if hasattr(members_one, "to_dict")
            else vars(members_one)
        )
        if members_one
        else members_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"members_one": members_one},
    }
    return res


async def post_members(
    request: Request,
    db: Session,
    raw_data: schemas.PostMembers,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    avatar_initials: str = raw_data.avatar_initials
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "user_id": user_id,
        "is_active": is_active,
        "created_at_dt": created_at_dt,
        "avatar_initials": avatar_initials,
    }
    new_members = models.Members(**record_to_be_added)
    db.add(new_members)
    db.commit()
    db.refresh(new_members)
    members_inserted_record = new_members.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"members_inserted_record": members_inserted_record},
    }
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJoYXJpaDkzQGdtYWlsLmNvbSIsICJ1c2VyX2lkIjogImJhMjMxNDgwYzU1MzQxM2ZhMTZjZjhkYmI1NmNjMDU3IiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogImhhcmlyYXZpY2hhbmRyYW4iLCAic2lnbnVwX3F1ZXN0aW9uIjogMCwgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODE2NzA3MDIsICJleHBpcnlfdGltZSI6IDE3ODE2NzA3MDJ9jRL16bY8Lwgp10Rp_QpaUbG9wLGJ5HBRl8OZMw6vo-Ol2eel5gGU6WSXKClb1ZoQjrMs30VAp1G44owpfXLIAQ",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_ee1b19522b1143e5ad68b5ebd190724b",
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


async def get_expense_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ExpenseCategories)
    query = query.filter(and_(models.ExpenseCategories.id == id))

    expense_categories_one = query.first()

    expense_categories_one = (
        (
            expense_categories_one.to_dict()
            if hasattr(expense_categories_one, "to_dict")
            else vars(expense_categories_one)
        )
        if expense_categories_one
        else expense_categories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"expense_categories_one": expense_categories_one},
    }
    return res


async def post_expense_categories(
    request: Request,
    db: Session,
    raw_data: schemas.PostExpenseCategories,
):
    user_id: Union[int, float] = raw_data.user_id
    label: str = raw_data.label
    icon: str = raw_data.icon
    color_tag: str = raw_data.color_tag
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "icon": icon,
        "label": label,
        "user_id": user_id,
        "color_tag": color_tag,
        "created_at_dt": created_at_dt,
    }
    new_expense_categories = models.ExpenseCategories(**record_to_be_added)
    db.add(new_expense_categories)
    db.commit()
    db.refresh(new_expense_categories)
    expense_categories_inserted_record = new_expense_categories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "expense_categories_inserted_record": expense_categories_inserted_record
        },
    }
    return res


async def put_expense_categories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutExpenseCategoriesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    label: str = raw_data.label
    icon: str = raw_data.icon
    color_tag: str = raw_data.color_tag
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ExpenseCategories)
    query = query.filter(and_(models.ExpenseCategories.id == id))
    expense_categories_edited_record = query.first()

    if expense_categories_edited_record:
        for key, value in {
            "id": id,
            "icon": icon,
            "label": label,
            "user_id": user_id,
            "color_tag": color_tag,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(expense_categories_edited_record, key, value)

        db.commit()

        db.refresh(expense_categories_edited_record)

        expense_categories_edited_record = (
            expense_categories_edited_record.to_dict()
            if hasattr(expense_categories_edited_record, "to_dict")
            else vars(expense_categories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"expense_categories_edited_record": expense_categories_edited_record},
    }
    return res


async def delete_expense_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ExpenseCategories)
    query = query.filter(and_(models.ExpenseCategories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        expense_categories_deleted = record_to_delete.to_dict()
    else:
        expense_categories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"expense_categories_deleted": expense_categories_deleted},
    }
    return res


async def put_members_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMembersId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    avatar_initials: str = raw_data.avatar_initials
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Members)
    query = query.filter(and_(models.Members.id == id))
    members_edited_record = query.first()

    if members_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "user_id": user_id,
            "is_active": is_active,
            "created_at_dt": created_at_dt,
            "avatar_initials": avatar_initials,
        }.items():
            setattr(members_edited_record, key, value)

        db.commit()

        db.refresh(members_edited_record)

        members_edited_record = (
            members_edited_record.to_dict()
            if hasattr(members_edited_record, "to_dict")
            else vars(members_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"members_edited_record": members_edited_record},
    }
    return res


async def delete_members_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Members)
    query = query.filter(and_(models.Members.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        members_deleted = record_to_delete.to_dict()
    else:
        members_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"members_deleted": members_deleted},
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


async def put_expenses_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutExpensesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    category_id: Union[int, float] = raw_data.category_id
    paid_by_member_id: Union[int, float] = raw_data.paid_by_member_id
    title: str = raw_data.title
    amount: float = raw_data.amount
    expense_date: str = convert_to_datetime(raw_data.expense_date)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Expenses)
    query = query.filter(and_(models.Expenses.id == id))
    expenses_edited_record = query.first()

    if expenses_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "amount": amount,
            "user_id": user_id,
            "category_id": category_id,
            "expense_date": expense_date,
            "created_at_dt": created_at_dt,
            "paid_by_member_id": paid_by_member_id,
        }.items():
            setattr(expenses_edited_record, key, value)

        db.commit()

        db.refresh(expenses_edited_record)

        expenses_edited_record = (
            expenses_edited_record.to_dict()
            if hasattr(expenses_edited_record, "to_dict")
            else vars(expenses_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"expenses_edited_record": expenses_edited_record},
    }
    return res


async def delete_expenses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Expenses)
    query = query.filter(and_(models.Expenses.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        expenses_deleted = record_to_delete.to_dict()
    else:
        expenses_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"expenses_deleted": expenses_deleted},
    }
    return res


async def get_settlements_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Settlements)
    query = query.filter(and_(models.Settlements.id == id))

    settlements_one = query.first()

    settlements_one = (
        (
            settlements_one.to_dict()
            if hasattr(settlements_one, "to_dict")
            else vars(settlements_one)
        )
        if settlements_one
        else settlements_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"settlements_one": settlements_one},
    }
    return res


async def post_settlements(
    request: Request,
    db: Session,
    raw_data: schemas.PostSettlements,
):
    from_member_id: Union[int, float] = raw_data.from_member_id
    to_member_id: Union[int, float] = raw_data.to_member_id
    amount: float = raw_data.amount
    note: str = raw_data.note
    settled_at_dt: str = convert_to_datetime(raw_data.settled_at_dt)

    record_to_be_added = {
        "note": note,
        "amount": amount,
        "to_member_id": to_member_id,
        "settled_at_dt": settled_at_dt,
        "from_member_id": from_member_id,
    }
    new_settlements = models.Settlements(**record_to_be_added)
    db.add(new_settlements)
    db.commit()
    db.refresh(new_settlements)
    settlements_inserted_record = new_settlements.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"settlements_inserted_record": settlements_inserted_record},
    }
    return res


async def put_settlements_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSettlementsId,
):
    id: str = raw_data.id
    from_member_id: Union[int, float] = raw_data.from_member_id
    to_member_id: Union[int, float] = raw_data.to_member_id
    amount: float = raw_data.amount
    note: str = raw_data.note
    settled_at_dt: str = convert_to_datetime(raw_data.settled_at_dt)

    query = db.query(models.Settlements)
    query = query.filter(and_(models.Settlements.id == id))
    settlements_edited_record = query.first()

    if settlements_edited_record:
        for key, value in {
            "id": id,
            "note": note,
            "amount": amount,
            "to_member_id": to_member_id,
            "settled_at_dt": settled_at_dt,
            "from_member_id": from_member_id,
        }.items():
            setattr(settlements_edited_record, key, value)

        db.commit()

        db.refresh(settlements_edited_record)

        settlements_edited_record = (
            settlements_edited_record.to_dict()
            if hasattr(settlements_edited_record, "to_dict")
            else vars(settlements_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"settlements_edited_record": settlements_edited_record},
    }
    return res


async def delete_settlements_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Settlements)
    query = query.filter(and_(models.Settlements.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        settlements_deleted = record_to_delete.to_dict()
    else:
        settlements_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"settlements_deleted": settlements_deleted},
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
            """X91T77xCMdMVQnWcn01VKuh4B0zqtotHR8wd8axtjbo=""",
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
