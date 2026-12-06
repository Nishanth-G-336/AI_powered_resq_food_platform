import os
import uvicorn
from app.config import settings

if __name__ == "__main__":
    print(f"Starting ResQ Food API on http://127.0.0.1:{settings.PORT}")
    print(f"Swagger API Docs: http://127.0.0.1:{settings.PORT}/docs")
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=int(os.environ.get("PORT", settings.PORT)),
        reload=False
    )
