# 주차별 강의 슬라이드

muse가 쓰는 강의 기획 노트(`materials/`)와 별개로, 수업에서 바로 쓰는 PowerPoint 슬라이드를 주차마다 한 개씩 둡니다. 각 슬라이드의 발표자 노트에 동영상 강의 대본을 적었습니다.

| 주차 | 파일 | 주제 |
|---|---|---|
| 1 | [week01.pptx](week01.pptx) | 오리엔테이션: 에이전트가 쓸 수 있는 소프트웨어를 만든다 |
| 2 | [week02.pptx](week02.pptx) | LLM 기초와 도구 호출: LLM은 답을 만들 뿐, 실행하지 않는다 |
| 3 | [week03.pptx](week03.pptx) | 에이전트 구조: 한 번의 호출에서 계획-실행-관찰 루프로 |
| 4 | [week04.pptx](week04.pptx) | MCP 개요: host·client·server와 도구·리소스·프롬프트 |
| 5 | [week05.pptx](week05.pptx) | 첫 MCP 서버: Python SDK로 stdio 서버를 만들고 Inspector로 확인 |
| 6 | [week06.pptx](week06.pptx) | 도구 설계: 입력 스키마, 설명문, 오류 메시지, 멱등성과 annotation |
| 7 | [week07.pptx](week07.pptx) | 리소스와 프롬프트: 결정 주체, URI 템플릿, 프롬프트 템플릿, 컨텍스트 설계 |
| 8 | [week08.pptx](week08.pptx) | 중간 데모: 데모 시나리오, 평가 기준, 실패 대비, midterm-v1 태그와 Release |
| 9 | [week09.pptx](week09.pptx) | 외부 API 연동: 인증키, .env와 비밀 관리, 타임아웃·재시도·캐시 래퍼, Actions Secrets |
| 10 | [week10.pptx](week10.pptx) | 데이터베이스·파일 연동과 보안: 의도 단위 DB 도구, 경로 가드, 권한 범위, 프롬프트 인젝션, Dependabot |

## GitHub 실습 흐름

학생들이 GitHub 기능을 학기 내내 팀 저장소에서 직접 써 보도록 주차별로 배치했습니다. GitHub 조작은 명령줄이 아니라 VS Code 화면(소스 제어, 상태 표시줄의 브랜치 버튼, GitHub Pull Requests·GitHub Actions 확장)을 기준으로 안내합니다. 이름·이메일 설정만 처음 한 번 VS Code 터미널에서 합니다. 1~10주차는 슬라이드에 반영했고, 11주차 이후는 해당 주차 슬라이드를 만들 때 넣습니다.

| 주차 | GitHub 기능 | 팀 저장소에서 하는 실습 |
|---|---|---|
| 1 | 개념(저장소, 세 구역, 커밋, push·pull)과 VS Code 9단계 | 개인 저장소를 만들어 Clone, 첫 커밋, Sync, 웹에서 고친 내용 받기 |
| 2 | 브랜치·PR 개념과 VS Code 9단계(브랜치 만들기 ~ 충돌 풀기), PR 리뷰, 이슈, Projects 보드, 브랜치 보호(Rulesets) | main 보호 규칙, 카드마다 이슈, `Closes #번호`로 PR 연결 |
| 3 | GitHub Actions 첫 워크플로 | pytest 자동 실행, 일부러 실패시킨 뒤 통과시키기, 필수 상태 체크 |
| 4 | PR·이슈 템플릿, Actions 검사 추가 | 설계도 v0 형식 검사 스텝 |
| 5–7 | 필수 상태 체크 (5주차: Rulesets에 test 체크 추가, 6주차: 스키마·멱등성 테스트와 팀 간 리뷰 이슈, 7주차: 리소스·프롬프트 테스트와 중간 데모 마일스톤) | SDK Client로 쓴 MCP 서버 테스트가 통과해야 병합 |
| 8 | 태그와 Release (VS Code: Git: Create Tag, Git: Push Tags) | `midterm-v1` 릴리스와 자동 변경 기록, 피드백 이슈 |
| 9–10 | Actions Secrets, 비밀 탐지·push 차단 (9주차), Dependabot (10주차) | API 키를 Secrets로 관리, dependabot.yml과 경고 확인, Dependabot PR을 VS Code에서 검토 |
| 11–15 | Actions 배포(CD), 스프린트 보드 | main 병합 시 자동 배포, 최종 릴리스 |
