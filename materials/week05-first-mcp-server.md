# 5주차 첫 MCP 서버 실습 강의안 (Day 7 기획, 2026-12-21)

주제: Python 공식 SDK로 로컬(stdio) MCP 서버를 처음 구현하고, MCP Inspector로 연결해 도구 목록 조회와 호출까지 확인한다.
형식: 녹화 동영상 75분(강의실 활동 전 시청) + 강의실 팀 활동 75분.
연결: 4주차 설계도 v0(`design/blueprint-v0.md`)의 tool 항목 중 가장 단순한 읽기 도구 1–2개를 실제로 구현하는 주다. 2주차 도구 명세 카드 → 4주차 설계도 v0 → 5주차 동작하는 코드로 이어진다. 이번 주는 "동작하게 만들기"가 목표이고, 도구 설명문·스키마·오류 설계의 본격적인 다듬기는 6주차에서 한다.

## SDK 사실 확인 (2026-12-21 웹 검색 + 로컬 실행으로 검증)
- 공식 Python SDK는 PyPI `mcp` 패키지, 현재 v2 계열이다(검색 확인 시점 2.3.0, 2026-12-21 로컬 설치 시 2.4.0). v1의 `from mcp.server.fastmcp import FastMCP`는 v2에서 제거되어 `ModuleNotFoundError`가 나고, 대신 `from mcp.server import MCPServer`를 쓴다. PyPI의 별도 `fastmcp` 패키지(Prefect)는 공식 SDK와 다른 프레임워크이므로 강의에서는 공식 SDK만 쓴다.
- 도구 등록은 `@mcp.tool()` 데코레이터(괄호 있음). 함수 이름이 도구 이름, docstring이 도구 설명, 타입 힌트와 기본값이 입력 스키마(`inputSchema`)가 된다. 반환 타입 힌트에서 출력 스키마(`outputSchema`)도 생성된다.
- `mcp.run()`은 기본값이 stdio 전송이다. 호스트(또는 Inspector)가 서버 파일을 자식 프로세스로 띄우고 stdin/stdout으로 JSON-RPC를 주고받는다. 따라서 stdio 서버에서는 `print()`를 쓰면 프로토콜이 깨진다. 로그는 stderr로 보내야 한다.
- 오류 처리: 일반 예외(`ValueError` 등)를 던지면 클라이언트에는 "Error executing tool ..." 같은 일반 메시지만 가고 원래 메시지는 모델에 전달되지 않는다(로컬 실행으로 확인). 모델이 읽을 오류 메시지를 보내려면 `from mcp.server.mcpserver.exceptions import ToolError`를 던져야 메시지가 그대로 전달된다. 이 차이는 6주차 도구 설계의 핵심 소재로 예고만 하고, 이번 주에는 `ToolError` 사용법만 익힌다.
- 테스트 클라이언트: MCP Inspector(공식 도구, v2 계열)는 `npx @modelcontextprotocol/inspector`로 웹 UI를 띄우거나 `--cli`로 스크립트 실행이 가능하다. Node.js 22 이상이 필요하다. stdio 서버는 실행 명령을 인자로 넘기면 Inspector가 서버를 띄워 연결한다. 로컬에서 Inspector CLI로 예제 서버의 `tools/list` 응답(도구 이름·설명·입력/출력 스키마)을 받는 것까지 확인했다.
- SDK 버전을 개강 직전(2027-02)에 고정(pin)한다는 Day 2 계획은 유지한다. 동영상 코드 화면은 고정 버전 기준으로 다시 촬영/확인한다.

## 5주차 학습 목표
수업이 끝나면 학생은 다음을 할 수 있다.
1. uv 프로젝트에 공식 SDK(`mcp`)를 설치하고, `MCPServer` 객체와 `@mcp.tool()`로 도구 2개짜리 서버를 작성한다.
2. 타입 힌트·기본값·docstring이 각각 입력 스키마의 필수/선택 항목과 도구 설명으로 어떻게 변환되는지 Inspector 화면에서 확인해 설명한다.
3. Inspector(웹 UI 또는 CLI)로 stdio 서버에 연결해 `tools/list`와 `tools/call`을 실행하고, 정상 응답과 오류 응답(`ToolError`)을 구분한다.
4. stdio 전송에서 `print()`가 왜 금지되는지(stdout이 프로토콜 채널) 설명하고, 디버깅 출력을 stderr로 보낸다.
5. 팀 설계도 v0의 tool 1–2개를 구현해 팀 저장소에 PR로 병합하고, 실행 방법을 README에 적는다.

## 동영상 강의 구성 (75분)
| 구간 | 시간 | 내용 | 화면/시연 |
|---|---|---|---|
| 4주차 복습과 오늘의 목표 | 0–10분 | 설계도 v0에서 tool 항목 고르기. 오늘 만들 것: 제주 샘플 데이터 도구 2개짜리 서버 + Inspector 연결. resources/prompts는 7주차로 미룸 | 설계도 v0 표에서 tool 행 하이라이트 |
| 프로젝트 준비 | 10–25분 | uv 프로젝트 생성, `uv add mcp`, Python 3.12. v1 `FastMCP` 임포트가 왜 실패하는지, 별도 `fastmcp` 패키지와 혼동 주의 | 터미널 시연, 일부러 옛 임포트 오류 보여주기 |
| 첫 도구 작성 | 25–45분 | `MCPServer` 생성, `@mcp.tool()`, 타입 힌트·기본값·docstring이 스키마와 설명이 되는 과정. 아래 예제 코드 `list_places`/`recommend_place` 완성 | 코드 작성 시연 + 생성될 스키마 예측해 보기 |
| 실행과 Inspector 연결 | 45–60분 | `mcp.run()`의 stdio 의미, `print()` 금지와 stderr 로그. Inspector 웹 UI로 연결해 도구 목록·호출 폼·결과 확인, CLI 모드(`--cli ... --method tools/list`) 소개 | Inspector 화면 시연 |
| 오류 응답 맛보기와 강의실 안내 | 60–75분 | 잘못된 입력으로 호출해 오류 응답 확인. 일반 예외와 `ToolError`의 메시지 차이(6주차 예고). 강의실 산출물과 PR 제출 안내 | 오류 응답 화면 비교 |

동영상 시청 확인: 강의실 시작 시 3문항(도구 설명은 코드의 어디에서 오는가, stdio에서 print가 금지되는 이유, Inspector가 서버를 어떻게 실행하는가)으로 확인한다(1~4주차와 같은 방식, 제안).

## 예제 코드 (동영상 시연용, 2026-12-21 로컬 실행 검증 완료)
```python
"""제주 샘플 데이터로 만든 첫 MCP 서버 예제 (5주차)."""
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

mcp = MCPServer("jeju-sample")

PLACES = {
    "east": ["성산일출봉", "섭지코지", "우도"],
    "west": ["협재해수욕장", "한림공원", "오설록 티뮤지엄"],
    "south": ["천지연폭포", "중문관광단지", "산방산"],
    "north": ["제주공항", "용두암", "이호테우해변"],
}

@mcp.tool()
def list_places(region: str, limit: int = 3) -> list[str]:
    """제주 권역(east/west/south/north)의 관광지 이름을 최대 limit개 반환한다."""
    if region not in PLACES:
        raise ToolError(f"알 수 없는 권역: {region}. east/west/south/north 중 하나를 쓰세요.")
    return PLACES[region][:limit]

@mcp.tool()
def recommend_place(region: str, rainy: bool = False) -> str:
    """권역과 비 여부를 받아 관광지 하나를 추천한다."""
    places = list_places(region)
    if rainy:
        return f"비 오는 날 {region} 권역 추천: {places[-1]} (실내 대안 확인 필요)"
    return f"{region} 권역 추천: {places[0]}"

if __name__ == "__main__":
    mcp.run()  # stdio 전송 (기본값)
```
검증 내용: SDK 2.4.0에서 인메모리 클라이언트와 Inspector CLI(stdio) 양쪽으로 `tools/list`와 `tools/call`을 실행해 확인했다. `region`은 필수, `limit`·`rainy`는 기본값 있는 선택 항목으로 스키마가 생성됐고, 잘못된 권역 입력 시 `ToolError` 메시지가 오류 응답에 그대로 실렸다.

실행/확인 명령 예:
```bash
uv add mcp
uv run python server.py            # stdio 서버 실행 (클라이언트가 붙기 전에는 대기 상태)
npx @modelcontextprotocol/inspector uv run python server.py   # Inspector 웹 UI로 연결
```

## 강의실 활동 구성 (75분, 팀 활동)
| 구간 | 시간 | 활동 | 산출물 |
|---|---|---|---|
| 확인과 질의 | 0–10분 | 동영상 3문항 확인, 환경 점검(uv, Node 22+) | — |
| 예제 따라 만들기 | 10–30분 | 팀원 각자 예제 서버를 만들고 Inspector로 도구 목록·호출·오류 응답 확인. 막힌 팀은 오류 메시지부터 읽기 연습 | 개인 실행 확인 |
| 팀 도구 구현 | 30–55분 | 설계도 v0의 tool 중 읽기 도구 1–2개를 팀 서버(`server.py`)로 구현. 데이터는 샘플/하드코딩 허용(실데이터 연동은 9주차). 역할 분담: 코드, Inspector 검증, README | 팀 `server.py` |
| PR 병합과 기록 | 55–70분 | 브랜치에서 PR 올려 팀원 리뷰 후 병합. README에 실행 방법과 도구 목록 기록. 설계도 v0에서 구현한 항목에 표시 | 병합된 PR, README 갱신 |
| 마무리 | 70–75분 | 산출물 링크 제출, 출구 티켓(오늘 가장 오래 막힌 지점 1가지) | 링크+출구 티켓 |

### 주차 산출물 체크리스트 (제안)
- [ ] 팀 저장소에 `server.py`가 있고, 적힌 실행 명령으로 Inspector에서 도구 목록이 보인다.
- [ ] 도구 1개 이상이 설계도 v0의 tool 항목과 대응한다(어느 항목인지 README나 PR 설명에 명시).
- [ ] 잘못된 입력에 대한 오류 응답이 `ToolError` 메시지로 확인된다.
- [ ] PR이 병합됐고, README에 실행 방법·도구 목록이 있다.

## 평가와의 연결 (제안)
- 5주차 산출물은 2~4주차와 같이 완료 여부로 확인한다. 코드 품질·도구 설명의 질은 6주차 도구 설계에서 다듬은 뒤 8주차 미니 프로젝트 발표에서 평가에 반영한다.
- 출구 티켓의 "막힌 지점"을 모아 6주차 동영상 도입부 FAQ로 쓴다.

## 강의자 준비 체크리스트
- [ ] 개강 직전(2027-02) SDK 버전 고정 후 예제 코드 재검증, 동영상 코드 화면 갱신
- [ ] 실습실 Node.js 22+ 설치 여부 확인(Inspector용). 안 되면 학생 노트북 기준 안내문 준비
- [ ] uv 설치 안내문(운영체제별)과 오프라인 대안(pip+venv) 준비
- [ ] 자주 나는 오류 모음: 옛 `FastMCP` 임포트, `print()`로 프로토콜 깨짐, Inspector 연결 시 작업 디렉터리 문제

## 미결정·제안 구분
- 확정(Ahn): Python, 팀 2주차 구성, 동영상+강의실 쌍, GitHub 사용법 포함, 제주도 주제 샘플 데이터.
- 제안(미확정): 예제 서버 주제와 도구 구성, 산출물 체크리스트, 완료 여부 확인 방식의 평가 연결, 시청 확인 방식.
- Ahn 결정 필요: 기존 미결정 그대로 — LLM API 정책(실제 LLM 실습 도입 주차 전까지), 팀 규모·구성 방식, 팀 저장소 공개 범위, 미니 프로젝트 형태. 5주차 설계로 새 결정 사항은 늘지 않았다. Inspector만으로 실습이 끝나므로 LLM API 정책 없이도 5주차는 진행 가능하다.
