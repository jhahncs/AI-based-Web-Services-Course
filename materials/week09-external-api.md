# 9주차 외부 API 연동 강의안 (Day 11 기획, 2026-12-25)

주제: 인증, 비밀 관리, 속도 제한, 캐싱 — 중간 데모의 샘플 데이터를 실제 제주 공공 API로 교체한다.
형식: 녹화 동영상 75분(강의실 활동 전 시청) + 강의실 팀 활동 75분.
전제: 8주차 중간 데모 피드백 백로그가 팀 저장소 이슈로 등록돼 있고, 팀 서버가 Inspector에서 동작한다.

## 9주차 학습 목표
수업이 끝나면 학생은 다음을 할 수 있다.
1. 공공데이터포털 활용신청부터 인증키 확인까지의 절차를 설명하고, 자기 팀 API 키를 발급받는다.
2. 인증키를 코드·저장소에 넣지 않고 환경변수와 `.gitignore`로 관리하며, `.env.example`만 공유한다.
3. 타임아웃·재시도(429/5xx만, 지수 백오프)·캐시(TTL)를 갖춘 API 호출 래퍼를 구현한다.
4. 외부 API 오류를 6주차 원칙대로 모델이 읽을 수 있는 도구 오류 메시지로 변환한다.

## 사실 확인 (2026-12-25 웹 검색)
- 공공데이터포털 Open API는 회원가입 → 활용신청(개발계정) → 승인(자동/심의) → 인증키 확인 순서로 쓴다. 인증키는 계정당 1개이며 활용신청한 모든 API에 공통으로 쓰이므로, 한 번 새면 그 계정의 모든 API 트래픽을 남이 쓸 수 있다. 재발급하면 이전 키는 폐기된다.
- 신청 가능 트래픽은 API마다 다르다. 예: 기상청 단기예보 조회서비스 개발계정 10,000건/일, 자동승인. 요청변수는 `ServiceKey`(필수), `pageNo`, `numOfRows`, `dataType`(XML/JSON, 기본 XML), `base_date`, `base_time`, `nx`, `ny`이며 서비스 URL은 `https://apis.data.go.kr/1360000/VilageFcstInfoService_2.0`이다. 제주시 격자는 기존 조사(`materials/jeju-data-sources.md`) 기준 nx=52, ny=38.
- 인증키에는 Encoding/Decoding 두 형태가 표시될 수 있다. HTTP 라이브러리의 `params`로 넘길 때는 Decoding 키를 넣고 인코딩은 라이브러리가 한 번만 하게 한다(Encoding 키를 params로 넘기면 `%`가 다시 인코딩돼 등록되지 않은 키 오류가 난다).
- `httpx`는 기본 타임아웃 5초가 있지만 명시적으로 설정하는 것을 원칙으로 한다. `httpx.Timeout(전체 기본값, connect=...)`로 단계별 타임아웃을 나눌 수 있고, `AsyncClient`를 재사용하면 연결 풀링이 된다.
- 개강 전(2027-02)에 각 API의 최신 상태·트래픽·요청변수를 다시 확인할 것. 제주 데이터 소스 14개 목록은 `materials/jeju-data-sources.md` 참조.

## 동영상 강의 구성 (75분)
| 구간 | 시간 | 내용 | 화면/시연 |
|---|---|---|---|
| 왜 지금 실제 API인가 | 0–10분 | 중간 데모 피드백 연결, 샘플 데이터와 실제 데이터의 차이(신선도·오류·제한) | 8주차 백로그 이슈 예시 |
| 공공데이터포털과 인증키 | 10–25분 | 활용신청 절차, 개발/운영계정, 트래픽 한도, Encoding/Decoding 키 함정 | 포털 화면(개인정보 가림), 기상청 단기예보 예시 |
| 비밀 관리 | 25–40분 | 환경변수, `.env` + `.env.example`, `.gitignore` 확인, 키가 커밋됐을 때 재발급 절차 | `git status`로 `.env`가 안 보이는 것 시연 |
| 호출 래퍼 설계 | 40–60분 | 타임아웃, 재시도는 429/5xx만+지수 백오프, 캐시 TTL, 오류를 도구 메시지로 변환 | 아래 예제 코드 시연 |
| 속도 제한과 예의 | 60–70분 | 일일 트래픽 계산(팀원 수×호출), 캐시로 줄이기, 출처 표기·이용허락 | 트래픽 계산 예시 |
| 강의실 안내 | 70–75분 | 팀 산출물, 키 발급이 안 된 팀의 폴백(샘플 데이터 유지+래퍼만 구현) | 체크리스트 |

## 강의실 활동 구성 (75분, 팀 활동)
| 구간 | 시간 | 활동 | 산출물 |
|---|---|---|---|
| 확인·스탠드업 | 0–10분 | 동영상 확인 3문항, 백로그 이슈 점검 | — |
| 비밀 관리 점검 | 10–20분 | `.gitignore`에 `.env` 추가, `.env.example` 작성, 저장소 히스토리에 키가 없는지 확인 | `.env.example` PR |
| API 연동 구현 | 20–50분 | 팀 도구 1개를 실제 API 호출로 교체(호출 래퍼 경유), Inspector로 성공·오류 경로 확인 | 갱신된 `server.py` |
| 다른 팀 교차 확인 | 50–65분 | 다른 팀이 README만 보고 실행 가능한지 확인(키 발급 안내 포함) | 교차 확인 메모 |
| PR 병합·마무리 | 65–75분 | PR 병합, README에 데이터 출처·키 발급 방법 기록 | 병합된 PR |

주차 산출물: 실제 API를 호출하는 도구 1개 이상, `.env.example`, 출처가 적힌 README, 병합된 PR.
폴백: 키 발급·승인이 늦은 팀은 샘플 데이터로 래퍼(타임아웃·재시도·캐시)까지 구현하고, 키가 오면 환경변수만 채워 교체한다. 승인 대기가 진도를 막지 않게 한다.
준비 지시: 키 발급 신청은 8주차 중간 데모 전후에 미리 하게 안내한다(`materials/jeju-data-sources.md` 운영 메모와 동일).

## 예제 코드: 호출 래퍼 (실행 검증 완료)
`httpx` 0.29.0, MockTransport로 실제 키·네트워크 없이 검증했다: 429 응답 시 재시도 후 성공, 같은 파라미터 재호출 시 캐시 히트로 추가 호출 없음, 환경변수 없으면 안내 메시지와 함께 실패.

```python
import asyncio, os, time
import httpx

_cache: dict[str, tuple[float, dict]] = {}
TTL_SECONDS = 600

async def fetch_json(url: str, params: dict) -> dict:
    key = os.environ.get("DATA_GO_KR_KEY")
    if not key:
        raise RuntimeError("DATA_GO_KR_KEY 환경변수가 없습니다. .env.example을 참고하세요.")
    cache_key = url + "?" + "&".join(f"{k}={v}" for k, v in sorted(params.items()))
    now = time.monotonic()
    if cache_key in _cache and now - _cache[cache_key][0] < TTL_SECONDS:
        return _cache[cache_key][1]
    async with httpx.AsyncClient(timeout=httpx.Timeout(10.0, connect=3.0)) as client:
        for attempt in range(3):
            try:
                resp = await client.get(url, params={**params, "serviceKey": key})
            except httpx.TimeoutException:
                if attempt == 2:
                    raise RuntimeError("외부 API 응답 시간 초과") from None
                await asyncio.sleep(0.5 * 2**attempt)
                continue
            if resp.status_code == 429 or resp.status_code >= 500:
                if attempt == 2:
                    raise RuntimeError(f"외부 API 오류 {resp.status_code}")
                await asyncio.sleep(0.5 * 2**attempt)
                continue
            resp.raise_for_status()
            data = resp.json()
            _cache[cache_key] = (now, data)
            return data
    raise RuntimeError("도달 불가")
```

강의 포인트:
- 캐시 키에 인증키를 넣지 않는다(파라미터만으로 구성). 키가 로그·캐시 키에 남지 않게 한다.
- 재시도는 멱등한 조회(GET)이고 429/5xx일 때만. 4xx(잘못된 파라미터·키)는 재시도해도 같으므로 즉시 오류로 반환한다.
- 도구 함수에서는 이 `RuntimeError` 메시지를 6주차 원칙대로 `ToolError`로 감싸 모델에 전달한다. 원본 응답 전문·키는 메시지에 넣지 않는다.
- TTL은 데이터 신선도로 정한다: 날씨는 수십 분, 버스 도착은 수십 초 수준으로 팀이 근거를 적는다(제안).

## 평가·확인 (제안)
- 완료 여부로 확인: 실제 API 도구 1개, `.env.example`, README 출처 표기, 병합된 PR.
- 감점 게이트: 인증키를 저장소에 커밋한 경우(8주차 평가표의 비밀 키 게이트와 동일). 발견 시 재발급+히스토리 정리 절차를 밟게 한다.

## 미결정·제안 구분
- 확정(Ahn): Python, 팀 프로젝트 조기 시작, 제주 데이터 주제, GitHub 산출물 축적.
- 제안(미확정): TTL 기준값, 완료 확인 방식, 키 발급 사전 안내 시점(8주차 전후).
- Ahn 결정 필요: 신규 없음. 기존 미결정(LLM API 정책, 팀 규모·구성 방식, 팀 저장소 공개 범위, 중간 데모 성적 반영·운영 방식) 그대로. 9주차도 Inspector만으로 진행 가능하고, 공공데이터포털 키는 무료 발급이라 LLM API 정책과 무관하다.
