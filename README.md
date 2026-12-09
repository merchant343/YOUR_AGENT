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

## Docker

```powershell
docker compose up --build
```

CI는 `main` push와 pull request에서 테스트 및 Docker 이미지 빌드를 수행합니다.
`v*` 태그를 push하면 CD가 이미지를 Docker Hub에 publish합니다.

```powershell
git tag v1.0.0
git push origin v1.0.0
```

GitHub Secrets에 다음 값을 설정해야 합니다.

```text
DOCKERHUB_USERNAME
DOCKERHUB_TOKEN
FACTCHAT_API_KEY
FACTCHAT_MODEL
DEPLOY_HOST
DEPLOY_USER
DEPLOY_SSH_KEY
```

ChatKHU 주소와 모델명은 배포 서버의 환경변수로 설정합니다.
