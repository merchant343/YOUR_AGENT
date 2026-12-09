# YOUR_AGENT

## 웹 실행

```powershell
python -m uvicorn app.web:app --reload
```

브라우저에서 `http://127.0.0.1:8000/docs`를 열면 API 문서를 확인할 수 있습니다.

`POST /answer` 요청 형식:

```json
{
  "question": "환불 기간은 언제까지인가요?",
  "chunks": [
    {"chunk_id": "chunk-1", "text": "환불은 구매 후 7일 이내 신청할 수 있습니다."}
  ]
}
```

응답에는 요약 항목, `chunk_id` 출처, `llm_calls`, `llm_failures`,
`discarded_count` 통계가 포함됩니다.
