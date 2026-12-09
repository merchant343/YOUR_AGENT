import os

from fastapi import Body, FastAPI
from fastapi.responses import JSONResponse

from app.factchat import FactChatClient
from app.youragent import YourAgent


def create_app(agent):
    app = FastAPI(title="YOUR_AGENT")

    @app.get("/health")
    async def health():
        return {"status": "ok"}

    @app.post("/answer")
    async def answer(payload: dict = Body(...)):
        if not isinstance(payload, dict):
            return JSONResponse({"detail": "payload must be an object"}, status_code=400)

        question = payload.get("question")
        chunks = payload.get("chunks")
        if not isinstance(question, str) or not question.strip():
            return JSONResponse({"detail": "question is required"}, status_code=400)
        if not isinstance(chunks, list):
            return JSONResponse({"detail": "chunks must be a list"}, status_code=400)

        return agent.search_and_summarize(question, chunks)

    return app


app = create_app(
    YourAgent(
        llm_client=FactChatClient(
            base_url=os.getenv(
                "FACTCHAT_BASE_URL",
                "https://factchat-cloud.mindlogic.ai/v1/gateway",
            ),
            model=os.getenv("FACTCHAT_MODEL", "gpt-6-luna"),
        )
    )
)
