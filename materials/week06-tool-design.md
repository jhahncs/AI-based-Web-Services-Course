# 6주차 도구 설계 강의안 (Day 8 기획, 2026-12-22)

주제: 5주차에 동작하게 만든 팀 MCP 서버의 도구를 "모델이 올바르게 고르고, 잘못 불러도 스스로 고칠 수 있는" 도구로 다듬는다. 입력 스키마, 설명문, 오류 반환, 멱등성과 도구 annotation이 핵심이다.
형식: 녹화 동영상 75분(강의실 활동 전 시청) + 강의실 팀 활동 75분.
연결: 2주차 도구 명세 카드의 "실패 시 반환·재시도 정책(멱등성)·권한 수준" 항목과 3주차 안전 규칙을 실제 코드로 옮기는 주다. 5주차가 "동작하게 만들기"였다면 6주차는 "잘못 불려도 망가지지 않게 만들기"이고, 여기서 다듬은 도구 품질이 8주차 중간 데모 평가에 반영된다.

## SDK·스펙 사실 확인 (2026-12-22 웹 검색 + 로컬 실행으로 검증)
- 입력 스키마 좁히기: `typing.Literal["east", "west", ...]`는 JSON Schema의 `enum`이 되어 허용값 밖 입력이 도구 본문 실행 전에 거부된다. `Annotated[int, Field(ge=1, le=10, description="...")]`(pydantic `Field`)는 `minimum`/`maximum`과 파라미터 설명으로 변환되고, 문자열은 `min_length`/`max_length`가 `minLength`/`maxLength`가 된다. SDK 2.4.0 로컬 실행으로 `tools/list` 스키마와 위반 입력의 오류 응답을 확인했다.
- 구조화 출력: 반환 타입을 pydantic `BaseModel`로 두면 `outputSchema`가 생성되고 응답에 `structuredContent`가 실린다(로컬 실행 확인). 원본 API 응답을 그대로 던지지 않고 필요한 필드만 골라 반환하는 설계와 연결한다.
- 도구 annotation: `@mcp.tool(annotations=ToolAnnotations(read_only_hint=True, idempotent_hint=True, open_world_hint=False))`처럼 `mcp.types.ToolAnnotations`로 붙이며, 와이어에서는 `readOnlyHint`/`destructiveHint`/`idempotentHint`/`openWorldHint`가 된다(로컬 실행 확인). 스펙상 annotation은 힌트일 뿐 보장이 아니고, 클라이언트는 신뢰할 수 있는 서버가 아니면 이를 믿지 말아야 한다. 즉 annotation이 도구 내부의 입력 검증·권한 확인을 대신하지 않는다. annotation을 안 붙인 도구는 기본적으로 "읽기 전용 아님·파괴적일 수 있음·멱등 아님"으로 취급된다.
- 오류 반환의 두 층위(로컬 실행 확인): 스키마 위반(허용값 밖 enum, 범위 초과)은 본문 실행 전에 SDK가 거부하고 검증 오류 메시지가 오류 응답에 실린다. 본문에서 던지는 `ToolError` 메시지도 오류 응답에 실리지만, 5주차 확인과 달리 SDK 2.4.0에서는 "Error executing tool ..." 접두사가 붙어 전달된다. 일반 예외는 여전히 메시지가 모델에 전달되지 않는다.
- 멱등성은 annotation 선언이 아니라 구현으로 만든다: 예제의 `save_favorite`는 집합(set)에 추가하는 방식이라 같은 입력을 두 번 불러도 상태가 같고, 그 사실을 `idempotent_hint=True`로 선언한다. 반대로 호출마다 새 ID를 발급해 행을 추가하는 "create" 도구는 멱등이 아니므로, 재시도 시 중복이 생긴다는 점을 설계에서 명시해야 한다.

## 6주차 학습 목표
수업이 끝나면 학생은 다음을 할 수 있다.
1. `Literal`과 `Field` 제약·설명으로 입력 스키마를 좁히고, Inspector의 `tools/list`에서 생성된 스키마를 확인한다.
2. 도구 설명문(docstring)을 "무엇을 하는가 + 언제 쓰는가 + 언제 쓰지 않는가" 구조로 다시 쓴다.
3. 스키마 위반·도메인 오류·내부 오류를 구분하고, 모델이 다음 행동을 정할 수 있는 오류 메시지(무엇이 잘못됐고, 무엇을 먼저/대신 하면 되는지)를 `ToolError`로 반환한다.
4. 자기 팀 도구가 읽기 전용인지, 파괴적인지, 멱등한지를 판단해 annotation을 붙이고, 멱등이 아닌 도구는 재시도 정책을 명시한다.
5. 반환값을 구조화 모델로 정리해 필요한 필드만 노출한다.

## 동영상 강의 구성 (75분)
| 구간 | 시간 | 내용 | 화면/시연 |
|---|---|---|---|
| 5주차 복습과 오늘의 목표 | 0–10분 | 동작하는 서버 ≠ 잘 설계된 도구. 모델은 이름·설명·스키마만 보고 도구를 고르고 인자를 채운다("추측하는 호출자"를 위한 API 설계) | 5주차 예제 도구의 스키마 화면 |
| 입력 스키마 좁히기 | 10–30분 | `Literal` enum, `Field`의 범위·길이·설명, 필수/선택과 기본값 설계. 스키마가 좁을수록 잘못된 호출이 본문 전에 걸러진다 | 예제 `list_places`를 다듬는 과정, 위반 입력 호출 시연 |
| 설명문 쓰기 | 30–45분 | docstring 구조(무엇/언제/언제 아님), 파라미터 설명, 나쁜 예→좋은 예 비교. 도구 이름은 동사 하나로 | 설명문 전후 비교표 |
| 오류 반환 설계 | 45–60분 | 세 층위(스키마 위반/도메인 오류 `ToolError`/내부 오류), 모델이 복구할 수 있는 메시지 작성법, 내부 정보·스택 노출 금지 | 오류 응답 3종 비교 |
| 멱등성과 annotation | 60–75분 | 읽기/쓰기/파괴/멱등 판단, `ToolAnnotations` 네 힌트와 기본값, 힌트는 보장이 아니라는 점, 강의실 안내 | `save_favorite` 예제, annotation 표 |

동영상 시청 확인: 강의실 시작 시 3문항(허용값을 제한하는 타입은 무엇인가, annotation이 보장이 아닌 이유, 멱등한 쓰기 도구의 예)으로 확인한다(1~5주차와 같은 방식, 제안).

## 예제 코드 (동영상 시연용, 2026-12-22 로컬 실행 검증 완료)
5주차 예제 서버를 다듬은 버전이다. `list_places`에 enum·범위·설명·구조화 출력·annotation을 적용하고, 멱등한 쓰기 도구 `save_favorite`를 추가했다.

```python
"""제주 샘플 데이터 MCP 서버 — 6주차 도구 설계 적용 버전."""
from typing import Annotated, Literal

from pydantic import BaseModel, Field

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

mcp = MCPServer("jeju-sample")
Region = Literal["east", "west", "south", "north"]
PLACES = {
    "east": ["성산일출봉", "섭지코지", "우도"],
    "west": ["협재해수욕장", "한림공원"],
    "south": ["천지연폭포", "산방산"],
    "north": ["용두암", "이호테우해변"],
}
FAVORITES: set[str] = set()


class PlaceList(BaseModel):
    region: Region
    places: list[str]
    total: int


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True, idempotent_hint=True, open_world_hint=False))
def list_places(
    region: Annotated[Region, Field(description="제주 권역. east=동부, west=서부, south=남부, north=북부")],
    limit: Annotated[int, Field(ge=1, le=10, description="반환할 최대 개수")] = 3,
) -> PlaceList:
    """제주 권역의 관광지 목록을 반환한다. 권역별 후보를 나열할 때 쓰고, 특정 장소의 상세 정보 조회에는 쓰지 않는다."""
    return PlaceList(region=region, places=PLACES[region][:limit], total=len(PLACES[region]))


@mcp.tool(annotations=ToolAnnotations(read_only_hint=False, destructive_hint=False, idempotent_hint=True, open_world_hint=False))
def save_favorite(
    place: Annotated[str, Field(min_length=1, max_length=50, description="즐겨찾기에 저장할 관광지 이름")],
) -> str:
    """관광지를 즐겨찾기에 저장한다. 같은 이름을 다시 저장해도 결과 상태는 같다(멱등)."""
    if place not in {p for v in PLACES.values() for p in v}:
        raise ToolError(f"알 수 없는 관광지: {place}. list_places로 후보를 먼저 확인하세요.")
    FAVORITES.add(place)
    return f"저장됨: {place} (현재 {len(FAVORITES)}개)"


if __name__ == "__main__":
    mcp.run()  # stdio 전송 (기본값)
```

검증 내용(SDK 2.4.0, stdio 클라이언트로 실행): `tools/list`에서 `region`의 `enum`, `limit`의 `minimum`/`maximum`/기본값/설명, `PlaceList` 출력 스키마, 두 도구의 annotation이 확인됐다. `region="center"`와 `limit=99`는 본문 실행 전에 검증 오류로 거부됐고, `save_favorite("우도")`를 두 번 불러도 개수가 1개로 유지됐으며, 없는 장소는 `ToolError` 메시지가 오류 응답에 실렸다.

## 강의실 활동 구성 (75분, 팀 활동)
| 구간 | 시간 | 활동 | 산출물 |
|---|---|---|---|
| 확인과 질의 | 0–10분 | 동영상 3문항 확인, 팀 스탠드업(이슈 보드 점검) | — |
| 도구 설계 리뷰 | 10–30분 | 다른 팀과 짝을 이뤄 서로의 `tools/list` 출력만 보고 "이 도구를 언제 부를지, 인자를 어떻게 채울지" 추측해 보기. 추측이 어긋난 지점이 설명문·스키마 수정 목록이 된다 | 리뷰 메모(어긋난 지점 목록) |
| 팀 도구 다듬기 | 30–55분 | 자기 팀 도구 전부에 스키마 제약·설명문·오류 메시지·annotation 적용. 쓰기 도구가 있으면 멱등 여부 판단과 재시도 정책 명시, 없으면 설계도 v0의 쓰기 도구 1개를 멱등하게 설계해 추가 | 갱신된 `server.py` |
| PR 병합과 기록 | 55–70분 | 브랜치 PR로 병합. PR 설명에 전후 스키마 차이와 오류 응답 예시 1건을 첨부. 도구 명세 카드의 멱등성·권한 항목 갱신 | 병합된 PR, 갱신된 명세 카드 |
| 마무리 | 70–75분 | 산출물 링크 제출, 출구 티켓(우리 도구 중 가장 설명하기 어려웠던 것) | 링크+출구 티켓 |

### 주차 산출물 체크리스트 (제안)
- [ ] 팀 도구 전부에 annotation이 붙어 있고, 읽기/쓰기·멱등 판단 근거가 PR 설명이나 명세 카드에 적혀 있다.
- [ ] 허용값이 정해진 파라미터는 `Literal`(또는 동등한 제약)로 좁혀져 있고, 숫자·문자열 파라미터에 범위/길이 제약과 설명이 있다.
- [ ] 잘못된 입력 1건 이상에 대해 모델이 다음 행동을 알 수 있는 오류 메시지가 확인된다(스키마 위반 또는 `ToolError`).
- [ ] 도구 설명문이 "무엇/언제/언제 아님" 구조를 갖추고, 다른 팀 리뷰 메모의 지적이 반영됐거나 반영하지 않은 이유가 적혀 있다.

## 평가와의 연결 (제안)
- 6주차 산출물은 완료 여부로 확인하되, 체크리스트 항목은 8주차 중간 데모 평가 기준(도구 설계 품질)으로 그대로 이어진다. 학생에게 이 연결을 미리 알린다.
- 다른 팀 리뷰 메모는 과정 평가 근거로 팀 저장소에 남긴다.

## 강의자 준비 체크리스트
- [ ] 개강 직전(2027-02) SDK 버전 고정 후 예제 코드 재검증(`ToolAnnotations` 필드명, `ToolError` 메시지 접두사 등 버전 민감 지점)
- [ ] 설명문 나쁜 예→좋은 예 비교표 슬라이드 준비(동영상 30–45분 구간)
- [ ] 팀 짝짓기(리뷰 페어) 배정표 준비

## 미결정·제안 구분
- 확정(Ahn): Python, 팀 2주차 구성, 동영상+강의실 쌍, GitHub 사용법 포함, 제주도 주제 샘플 데이터, 팀 프로젝트 조기 시작.
- 제안(미확정): 예제 코드 구성, 산출물 체크리스트, 완료 여부 확인과 8주차 평가 연결, 시청 확인 방식, 팀 간 리뷰 방식.
- Ahn 결정 필요: 신규 없음. 기존 미결정 그대로 — LLM API 정책, 팀 규모·구성 방식, 팀 저장소 공개 범위, 미니 프로젝트 형태. 6주차도 Inspector만으로 진행 가능해 LLM API 정책 없이 설계할 수 있다.
