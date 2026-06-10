from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class ExpenseCategories(BaseModel):
    user_id: int
    label: str
    icon: Optional[str]=None
    color_tag: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadExpenseCategories(BaseModel):
    user_id: int
    label: str
    icon: Optional[str]=None
    color_tag: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Expenses(BaseModel):
    user_id: int
    category_id: int
    paid_by_member_id: int
    title: str
    amount: float
    expense_date: str
    created_at_dt: Optional[Any]=None


class ReadExpenses(BaseModel):
    user_id: int
    category_id: int
    paid_by_member_id: int
    title: str
    amount: float
    expense_date: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Members(BaseModel):
    user_id: int
    name: str
    avatar_initials: Optional[str]=None
    is_active: int
    created_at_dt: Optional[Any]=None


class ReadMembers(BaseModel):
    user_id: int
    name: str
    avatar_initials: Optional[str]=None
    is_active: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Settlements(BaseModel):
    from_member_id: int
    to_member_id: int
    amount: float
    note: Optional[str]=None
    settled_at_dt: Optional[Any]=None


class ReadSettlements(BaseModel):
    from_member_id: int
    to_member_id: int
    amount: float
    note: Optional[str]=None
    settled_at_dt: Optional[Any]=None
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




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostExpenses(BaseModel):
    user_id: int = Field(...)
    category_id: int = Field(...)
    paid_by_member_id: int = Field(...)
    title: str = Field(..., max_length=150)
    amount: Any = Field(...)
    expense_date: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMembers(BaseModel):
    user_id: int = Field(...)
    name: str = Field(..., max_length=100)
    avatar_initials: Optional[str]=None
    is_active: int = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostExpenseCategories(BaseModel):
    user_id: Union[int, float] = Field(...)
    label: str = Field(..., max_length=100)
    icon: Optional[str]=None
    color_tag: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutExpenseCategoriesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    label: str = Field(..., max_length=100)
    icon: Optional[str]=None
    color_tag: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMembersId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    avatar_initials: Optional[str]=None
    is_active: Union[int, float] = Field(...)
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



class PutExpensesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    category_id: Union[int, float] = Field(...)
    paid_by_member_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=150)
    amount: Any = Field(...)
    expense_date: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSettlements(BaseModel):
    from_member_id: Union[int, float] = Field(...)
    to_member_id: Union[int, float] = Field(...)
    amount: Any = Field(...)
    note: Optional[str]=None
    settled_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSettlementsId(BaseModel):
    id: str = Field(..., max_length=100)
    from_member_id: Union[int, float] = Field(...)
    to_member_id: Union[int, float] = Field(...)
    amount: Any = Field(...)
    note: Optional[str]=None
    settled_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetExpensesIdQueryParams(BaseModel):
    """Query parameter validation for get_expenses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMembersIdQueryParams(BaseModel):
    """Query parameter validation for get_members_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetExpenseCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_expense_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteExpenseCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_expense_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMembersIdQueryParams(BaseModel):
    """Query parameter validation for delete_members_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteExpensesIdQueryParams(BaseModel):
    """Query parameter validation for delete_expenses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSettlementsIdQueryParams(BaseModel):
    """Query parameter validation for get_settlements_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSettlementsIdQueryParams(BaseModel):
    """Query parameter validation for delete_settlements_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
