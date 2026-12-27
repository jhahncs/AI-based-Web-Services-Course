# 11주차 원격 MCP 서버 강의안 (Day 13 기획, 2026-12-27)

주제: HTTP 전송·배포·관찰 가능성 — 지금까지 내 컴퓨터 안에서만 돌던 팀 서버를, 다른 클라이언트가 URL로 접속하는 원격 서버로 바꾸고, 운영 중 무슨 일이 일어나는지 로그로 볼 수 있게 한다.
형식: 녹화 동영상 75분(강의실 활동 전 시청) + 강의실 팀 활동 75분.
전제: 10주차까지 팀 서버가 stdio로 동작하고, 입력 검증·권한 범위·비밀 관리가 적용돼 있다. 원격으로 여는 순간 10주차 방어가 그대로 공격 표면이 되므로, 보안 없이 배포부터 하지 않는다.

## 11주차 학습 목표
수업이 끝나면 학생은 다음을 할 수 있다.
1. stdio와 Streamable HTTP의 차이를 설명하고, 같은 서버 코드를 전송만 바꿔 HTTP로 띄운다.
2. 원격 서버의 인증(누가 호출할 수 있는가)과 전송 보안(HTTPS, Origin/Host 검증)이 왜 필요한지 설명한다.
3. 구조화 로그(도구 이름·소요 시간·결과 건수·오류 종류)로 호출을 추적하되, 비밀·개인정보를 로그에 남기지 않는다.
4. 배포 체크리스트(환경변수, 버전 고정, 헬스 확인, 롤백 태그)를 자기 팀 서버에 적용한다.

## 사실 확인 (2026-12-27 웹 검색 + 로컬 실행)
- MCP 스펙 최신 리비전 2026-07-28: 원격 전송은 Streamable HTTP 하나이며, 단일 엔드포인트(예: `POST /mcp`)에 JSON-RPC 요청을 POST로 보내고 서버는 JSON 또는 요청 범위의 SSE 스트림으로 답한다. 프로토콜 세션(`Mcp-Session-Id`)과 `initialize` 핸드셰이크가 사라져 무상태(stateless)이고, 모든 POST에 `MCP-Protocol-Version` 헤더가 필요하며 `Mcp-Method`(전 요청)·`Mcp-Name`(tools/call 등)이 본문을 미러링한다. 구 HTTP+SSE 전송(2024-11-05)은 deprecated라 신규 실습에서 쓰지 않는다.
- 인증: MCP에서 인가는 선택 사항이지만, HTTP 서버가 인가를 쓰면 OAuth 2.1 기반 인가 스펙을 따르는 것이 원칙이다. 서버는 OAuth Protected Resource Metadata(RFC 9728)를 게시하고 토큰의 audience를 검증하며, 클라이언트는 `Authorization: Bearer` 헤더로 토큰을 보낸다(쿼리 문자열 금지). 수업에서는 OAuth를 직접 구현하지 않고 개념과 경계만 다루며, 실습은 로컬 바인딩으로 범위를 제한한다(아래 폴백 참조).
- 서버 보안: 스펙은 서버가 `Origin` 헤더를 검증해 유효하지 않으면 403을 반환할 것을 요구하고, 로컬에서는 127.0.0.1 바인딩과 모든 연결의 인증을 권고한다(DNS rebinding 방어).
- Python SDK v2(로컬 설치 2.4.0): 전송 옵션은 `MCPServer(...)` 생성자가 아니라 `mcp.run()`에 준다. `mcp.run(transport="streamable-http", host="127.0.0.1", port=8765)`로 띄우면 클라이언트는 `http://127.0.0.1:8765/mcp`에 접속한다(기본값 host 127.0.0.1, port 8000, 경로 `/mcp`). `json_response=True`, `stateless_http=True`(2025-era 클라이언트 세션 추적 끄기), `max_request_body_size`(기본 4MiB) 같은 옵션이 있다.
- 로컬 실행 검증(2026-12-27, SDK 2.4.0): 위 코드로 서버를 띄우고 `tools/list`·`tools/call` POST(헤더 `MCP-Protocol-Version: 2026-07-28`, `Mcp-Method`, `Mcp-Name` 포함)가 200과 구조화 결과를 반환함을 확인했다. 잘못된 `Origin` 헤더는 403으로 거부됐고, 구조화 JSON 로그 한 줄(도구·지역·결과 건수·지연 ms)이 stderr에 남는 것도 확인했다.
- 개강 전(2027-02)에 스펙 리비전·SDK 버전·Inspector의 HTTP 접속 방식을 다시 확인할 것.

## 동영상 강의 구성 (75분)
| 구간 | 시간 | 내용 | 화면/시연 |
|---|---|---|---|
| 왜 원격인가 | 0–10분 | stdio는 호스트가 내 파일을 실행하는 방식이라 내 컴퓨터 밖에서는 못 쓴다. 원격 서버는 URL 하나로 여러 클라이언트가 접속한다. 대신 인증·HTTPS·운영 책임이 생긴다 | stdio vs HTTP 그림, 같은 서버 두 방식 실행 비교 |
| Streamable HTTP 구조 | 10–25분 | 단일 엔드포인트 POST, JSON/SSE 응답, 무상태 전환(세션·핸드셰이크 제거), 헤더 미러링(`MCP-Protocol-Version`·`Mcp-Method`·`Mcp-Name`)이 게이트웨이·로그에서 왜 유용한지 | curl로 `tools/list` POST를 보내고 헤더·본문을 해부 |
| 코드 전환과 로컬 실행 | 25–40분 | `mcp.run(transport="streamable-http", ...)` 한 줄 전환, 전송 옵션은 `run()`에, 127.0.0.1 기본 바인딩의 의미, Inspector로 HTTP 접속 | 제주 예제 서버를 HTTP로 띄우고 Inspector 연결 |
| 인증과 전송 보안 | 40–55분 | 인증 없는 공개 서버는 누구나 내 API 키·DB를 쓰는 서버다. OAuth 2.1 인가 스펙 개요(Bearer 헤더, audience 검증, 쿼리 문자열 금지), HTTPS 필수, Origin/Host 검증과 DNS rebinding, 10주차 방어와의 연결 | 잘못된 Origin이 403으로 막히는 시연 |
| 관찰 가능성 | 55–70분 | 구조화 로그(JSON 한 줄: 시각·도구·소요 시간·결과 건수·오류 종류), 요청 추적 ID, 로그에 비밀·개인정보·전문을 남기지 않기, 오류율·지연을 보는 법, stdio에서 print가 금지였던 이유와 stderr 로깅 | 도구 호출 후 로그 한 줄을 읽고 문제 상황 재구성 |
| 강의실 안내 | 70–75분 | 팀 서버 HTTP 전환, 다른 팀이 내 서버에 접속하는 교차 확인, 배포 체크리스트 작성 안내 | 체크리스트 슬라이드 |

## 강의실 활동 구성 (75분, 팀 활동)
| 구간 | 시간 | 활동 | 산출물 |
|---|---|---|---|
| 확인·스탠드업 | 0–10분 | 동영상 확인 3문항, 백로그 점검 | — |
| HTTP 전환 | 10–30분 | 팀 서버를 Streamable HTTP로 띄우고(127.0.0.1) Inspector로 tools/list·도구 호출 확인. stdio 실행 경로도 유지 | HTTP로 동작하는 `server.py` |
| 구조화 로그 추가 | 30–45분 | 도구 호출마다 JSON 로그 한 줄(도구·소요 시간·결과 건수·오류 종류). 비밀·인자 전문 로깅 금지 점검 | 로그 출력 예시 |
| 다른 팀 교차 접속 | 45–60분 | 지정된 상대 팀 서버 URL(강의실 네트워크 또는 로컬 공유 방식)에 접속해 도구 1개 호출, 실패 시 로그로 원인 찾기. 파괴·과부하 시도 금지 | 교차 확인 메모 |
| 배포 체크리스트·PR | 60–75분 | `design/deploy.md` 작성(환경변수 목록, 버전 고정, 실행 명령, 헬스 확인 방법, 롤백 태그), PR 병합 | `design/deploy.md`, 병합된 PR |

주차 산출물: HTTP 실행이 되는 `server.py`, 구조화 로그 예시, `design/deploy.md`, 교차 확인 메모, 병합된 PR.
확정(Ahn, 2026-12-27): 실제 공개 배포까지 필수다. 강의실에서 로컬 HTTP 실행과 교차 접속을 마친 뒤, 팀 서버를 공개 URL(HTTPS)로 배포하는 것까지 11주차 산출물에 포함한다. 배포 플랫폼은 Render 기본 + Railway 백업, 팀별 계정으로 확정한다(Ahn, 2026-12-27). 무료 조건·콜드 스타트 등 상세는 `materials/week11-deploy-platform-note.md` 참조. 개강 직전(2027년 2월) 무료 조건 재확인과 샘플 배포 스모크 테스트가 준비 사항이다. 공개 전 10주차 방어(입력 검증·최소 권한·비밀 관리)와 Origin 검증·인증 적용을 체크리스트로 확인한다.
안전 규칙: 실습 서버는 127.0.0.1 또는 강의실 네트워크 안에서만 열고, 인증 없는 서버를 공인 인터넷에 올리지 않는다. 교차 접속은 지정 상대 팀에만, 읽기 호출까지만 한다.

## 예제 코드: HTTP 실행 + 구조화 로그 (실행 검증 완료)
5주차 제주 예제 서버에 전송 전환과 로그를 붙인 형태다. SDK 2.4.0에서 `tools/list`·`tools/call` 200 응답, 잘못된 Origin 403, 로그 한 줄 출력을 확인했다.

```python
import json, logging, sys, time
from mcp.server import MCPServer

logging.basicConfig(stream=sys.stderr, level=logging.INFO, format="%(message)s")
log = logging.getLogger("jeju-mcp")
mcp = MCPServer("jeju-places")

@mcp.tool()
def search_places(region: str, limit: int = 5) -> list[dict]:
    """지역 이름으로 제주 관광지를 조회한다."""
    start = time.perf_counter()
    result = [{"name": "천지연폭포", "region": region}][:limit]
    # 구조화 로그: 도구·소요 시간·결과 건수만. 비밀·인자 전문은 남기지 않는다.
    log.info(json.dumps({
        "event": "tool_call", "tool": "search_places", "region": region,
        "result_count": len(result),
        "latency_ms": round((time.perf_counter() - start) * 1000, 2),
    }, ensure_ascii=False))
    return result

if __name__ == "__main__":
    # 전송 옵션은 생성자가 아니라 run()에 준다. 기본 바인딩은 127.0.0.1.
    mcp.run(transport="streamable-http", host="127.0.0.1", port=8765)
```

강의 포인트:
- 도구 코드는 그대로고 전송만 바뀐다. 그래서 6·7·10주차 설계(스키마·오류·권한)가 원격에서도 그대로 방어선이 된다.
- 로그는 사람이 읽는 문장이 아니라 기계가 셀 수 있는 JSON 한 줄로 남긴다. 오류 로그에는 오류 종류와 도구 이름까지만, 스택·비밀·개인정보는 넣지 않는다(6주차 오류 설계와 동일 원칙).
- `host="0.0.0.0"`으로 여는 순간 같은 네트워크의 누구나 접속할 수 있다. 여는 범위를 넓힐 때는 인증과 HTTPS가 먼저다.
- 배포 문서에는 "어떻게 띄우는가"만이 아니라 "죽었는지 어떻게 아는가"(헬스 확인)와 "어떻게 되돌리는가"(이전 태그로 롤백)를 적는다.

## 평가·확인 (제안)
- 완료 여부로 확인: HTTP 실행, 구조화 로그 예시, `deploy.md`, 교차 확인 메모.
- 감점 게이트: 인증 없는 서버를 공인 인터넷에 공개, 로그에 API 키·비밀 기록, 비밀 키 커밋(8~10주차 게이트와 동일 계열). 발견 시 즉시 내리고 수정 PR까지가 과제다.

## 미결정·제안 구분
- 확정(Ahn, 2026-12-27): 한 팀당 3~4명, 학생 자율 구성, 팀 저장소 public, 중간 데모는 완료 확인 위주(성적은 최종 발표 집중), 팀이 많으면 병렬 트랙/포스터식, LLM API 키는 학과/강의 예산 공용 키 제공. 기존 미결정 항목은 모두 확정됐다.
- 확정: 실제 공개 배포 필수(Ahn, 2026-12-27). 제안(미확정): 완료 확인 방식, 로그 필드 구성, 배포 플랫폼.
- 개강 전 준비: 배포 무료 조건 재확인·샘플 스모크 테스트, 공용 LLM 키의 제공 업체·모델, 팀별 사용량 한도, 키 배포·교체 절차.
