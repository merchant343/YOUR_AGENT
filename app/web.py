import os

from fastapi import Body, FastAPI
from fastapi.responses import HTMLResponse, JSONResponse

from app.factchat import FactChatClient
from app.youragent import YourAgent


def create_app(agent):
    app = FastAPI(
        title="자료 검색 및 요약 서비스",
        description="질문과 관련된 자료를 찾아 요약하고 출처를 표시합니다.",
    )

    @app.get("/", response_class=HTMLResponse, include_in_schema=False)
    async def home():
        return HTMLResponse(
            """<!doctype html>
<html lang="ko">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>자료 검색 및 요약</title>
<style>body{font-family:system-ui,sans-serif;max-width:800px;margin:40px auto;padding:0 20px;color:#172033}textarea,input,button{font:inherit;width:100%;box-sizing:border-box;padding:10px;margin:6px 0 16px}textarea{min-height:120px}button{background:#2563eb;color:white;border:0;border-radius:6px;cursor:pointer}article{background:#f1f5f9;padding:12px;margin:10px 0;border-radius:6px}.source{color:#475569;font-size:.9em}</style>
</head><body>
<h1>자료 검색 및 요약</h1>
<p>질문과 관련된 자료를 찾아 요약하고 내용의 출처를 표시합니다.</p>
<label for="question">질문</label>
<input id="question" placeholder="예: 환불 기간은 언제인가요?">
<label for="chunks">자료 목록 (JSON)</label>
<textarea id="chunks">[{"chunk_id":"chunk-1","text":"환불은 구매 후 7일 이내 신청할 수 있습니다."}]</textarea>
<button id="submit">검색하고 요약하기</button>
<div id="result" aria-live="polite"></div>
<script>
document.getElementById('submit').onclick=async()=>{
  const result=document.getElementById('result'); result.textContent='처리 중입니다...';
  try { const response=await fetch('/answer',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question:document.getElementById('question').value,chunks:JSON.parse(document.getElementById('chunks').value)})});
    const data=await response.json(); if(!response.ok) throw new Error(data.detail||'요청에 실패했습니다.');
    result.innerHTML=(data.items||[]).map(item=>`<article><div>${item.summary}</div><div class="source">출처: ${item.chunk_id}</div></article>`).join('')||'<p>관련 자료를 찾지 못했습니다.</p>';
    if(data.stats) result.innerHTML+=`<p>LLM 호출 ${data.stats.llm_calls}회 · 실패 ${data.stats.llm_failures}회 · 제외 ${data.stats.discarded_count}건</p>`;
  } catch(error) { result.textContent=error.message; }
};
</script></body></html>"""
        )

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
