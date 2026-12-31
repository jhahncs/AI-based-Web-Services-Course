# 5주차 첫 MCP 서버 실습
동영상 강의 (75분) · 설계도 v0의 tool을 동작하는 코드로 바꾼다

## 오늘의 학습 목표
- uv 프로젝트에 공식 SDK(mcp)를 설치한다
- MCPServer와 @mcp.tool()로 도구 2개짜리 서버를 작성한다
- 타입 힌트·기본값·docstring이 스키마와 설명이 되는 과정을 설명한다
- Inspector로 tools/list와 tools/call을 실행한다
> 0–10분. 4주차 설계도 v0에서 tool 행을 골라 오늘 구현함을 알린다. resources/prompts는 7주차로 미룬다.

## 진행 순서 (75분)
- 설계도 v0에서 tool 고르기 (10분)
- 프로젝트 준비: uv와 SDK 설치 (15분)
- 첫 도구 작성 (20분)
- 실행과 Inspector 연결 (15분)
- 오류 응답 맛보기와 강의실 안내 (15분)
> 오늘 목표는 "동작하게 만들기"다. 설명문·스키마 다듬기는 6주차에서 한다.

## 프로젝트 준비
- Python 3.12, uv로 프로젝트 생성
  - uv add mcp (공식 Python SDK, v2 계열)
- 옛 튜토리얼 주의
  - v1의 FastMCP 임포트는 v2에서 제거됨
  - 별도 fastmcp 패키지는 공식 SDK가 아님
- from mcp.server import MCPServer
> 10–25분. 일부러 옛 임포트 오류를 보여주고, SDK 버전은 개강 직전에 고정함을 알린다.

## 첫 도구 작성: 코드가 곧 스키마
- @mcp.tool() 데코레이터 (괄호 있음)
- 함수 이름 → 도구 이름
- docstring → 도구 설명
- 타입 힌트·기본값 → 입력 스키마의 필수/선택
- 반환 타입 힌트 → 출력 스키마
> 25–45분. list_places(region: str, limit: int = 3) 예제로 생성될 스키마를 먼저 예측하게 한다.

## 예제 서버: 제주 관광지 도구 2개
- list_places: 권역별 관광지 이름 반환
- recommend_place: 권역과 비 여부로 하나 추천
- 잘못된 권역은 ToolError로 안내
  - "east/west/south/north 중 하나를 쓰세요"
- 데이터는 샘플 하드코딩 (실데이터는 9주차)
> 코드 작성 시연. recommend_place가 list_places를 재사용하는 구조를 보여준다.

## 실행과 Inspector 연결
- mcp.run() 기본값은 stdio 전송
  - 호스트가 서버를 자식 프로세스로 띄운다
- stdio에서는 print() 금지
  - stdout이 프로토콜 채널, 로그는 stderr로
- Inspector: npx @modelcontextprotocol/inspector
  - Node.js 22 이상 필요, 웹 UI와 CLI 모드
> 45–60분. Inspector 화면에서 도구 목록·호출 폼·결과를 시연한다.

## 오류 응답 맛보기
- 일반 예외: 클라이언트에는 일반 메시지만 전달
  - 원래 메시지는 모델에 닿지 않는다
- ToolError: 메시지가 그대로 전달됨
  - 모델이 읽고 고칠 수 있는 오류가 된다
- 본격적인 오류 설계는 6주차
> 60–75분. 잘못된 입력으로 호출해 두 오류 응답을 비교해 보여준다.

## 자주 막히는 지점
- FastMCP 임포트 오류 (v1 코드 복사)
- print()로 프로토콜이 깨짐
- Inspector 연결 시 작업 디렉터리 문제
- 서버를 직접 실행하고 입력 대기를 멈춤으로 오해
  - 클라이언트가 붙기 전에는 대기 상태가 정상
> 강의실 실습 전에 오류 메시지부터 읽는 습관을 강조한다.

## 정리와 강의실 예고
- 핵심: 타입 힌트와 docstring이 도구 설계의 일부다
- 강의실 산출물: 팀 server.py, 병합된 PR, README
  - 설계도 v0의 읽기 도구 1–2개 구현
- 준비물: 설계도 v0, uv·Node 22+ 환경
> 강의실에서는 예제 따라 만들기 후 팀 도구 구현으로 이어짐을 예고하고 마친다.
