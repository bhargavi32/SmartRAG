import uvicorn
from .core.settings import settings

if __name__ == "__main__":
    uvicorn.run("src.api:app", host=settings.HOST, port=settings.PORT, reload=True)
