"""Aggregates every v1 route module. Register new feature routers here."""

from fastapi import APIRouter

from app.api.v1 import users

api_router = APIRouter()
api_router.include_router(users.router)
