print("Testing Python environment...")
print("Importing modules...")

# Test basic modules
try:
    import os
    import sys
    print("Basic modules imported")
except Exception as e:
    print(f"Basic modules failed: {e}")

# Test FastAPI
try:
    from fastapi import FastAPI
    print("FastAPI imported")
except Exception as e:
    print(f"FastAPI failed: {e}")

# Test SQLAlchemy
try:
    from sqlalchemy import create_engine
    print("SQLAlchemy imported")
except Exception as e:
    print(f"SQLAlchemy failed: {e}")

# Test asyncio
try:
    import asyncio
    print("asyncio imported")
except Exception as e:
    print(f"asyncio failed: {e}")

# Test httpx
try:
    import httpx
    print("httpx imported")
except Exception as e:
    print(f"httpx failed: {e}")

# Test models
try:
    from app.models import User
    print("Models imported")
except Exception as e:
    print(f"Models failed: {e}")

print("\nEnvironment test completed!")
