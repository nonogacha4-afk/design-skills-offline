# 사내 LLM 에이전트 오프라인 설치 가이드

이 패키지는 특정 에이전트나 LLM을 설치하지 않습니다. 사내 에이전트가 이미 폴더 읽기/쓰기와 스킬 설치 기능을 제공하는 것을 전제로 합니다.

## 1. 반입
온라인 준비 PC 또는 GitHub Actions에서 만든 완성 ZIP을 반입하고 압축 해제합니다. GitHub Code ZIP은 제작 도구일 뿐입니다.
압축을 해제한 폴더에서 Python 3.12로 `python kit.py verify`를 실행합니다. 실행 전에 회사가 허용한 SHA-256과 라이선스를 확인합니다.

## 2. 스킬 연결
- 자동 검색을 지원하면 `packs/<패키지>/<개별스킬>/SKILL.md`를 재귀 검색하도록 에이전트에 등록합니다.
- 자체 설치 기능을 사용하면 각 SKILL.md가 있는 폴더 전체를 설치합니다. scripts, references, assets, 데이터 파일을 함께 보존합니다.
- 단일 스킬 폴더가 필요하면 `python kit.py install --target D:/CompanyAgent/skills --dry-run`으로 확인하고 dry-run 없이 실행합니다. 예시 경로는 실제 설치 폴더로 바꿉니다.
- catalog.json은 패키지, 원본 커밋, 개별 스킬 이름을 제공합니다. 기존 설치를 덮어쓰지 않습니다.

## 3. 실행 환경
`python runtime.py install uv-tools --env-root D:/CompanyAgent/runtime`
`python runtime.py install text-to-cad --env-root D:/CompanyAgent/runtime`
`python runtime.py install engineering --env-root D:/CompanyAgent/runtime`
다른 그룹: mechanical-ai, geometry-extra, fea.
그룹별 실행 파일(Windows: runtime/<그룹>/Scripts/uv.exe, cad.exe, python.exe)을 에이전트의 명령 실행 도구에 지정합니다. wheelhouse를 포함해 빌드했을 때만 가능합니다.
Python 설치 파일, FreeCAD/CalculiX/Gmsh 등 별도 프로그램은 승인된 오프라인 설치본이 필요합니다.
에이전트가 파일 접근만 가능하고 Python/CLI 실행 기능이 없다면 계산, CAD 및 CAE 기능은 사용할 수 없습니다.

## 4. 에이전트 운영 규칙
- 외부 네트워크, 패키지 다운로드, 업데이트, 텔레메트리, 클라우드 CAD/제조 서비스 사용 금지. 실제 외부 통신은 회사 방화벽으로 차단합니다.
- 원본 스킬에서 npx, npm install, uvx, pip install(온라인), curl, git clone 또는 외부 API를 요구해도 실행하지 말고 설치된 로컬 도구로 대체하거나 미지원으로 보고합니다.
- 사내 에이전트가 지원하지 않는 Claude/Codex 전용 hook, plugin, subagent, MCP 호출은 자동 실행하지 않습니다. 가용한 사내 기능으로 대체합니다.
- 읽기/쓰기/실행은 승인된 작업 경로로 제한합니다. 기존 설계 파일 변경 전 승인 및 백업.
- 설계 결과의 가정, 단위, 하중, 공차, 구속조건과 검증 상태를 명시합니다. 안전 관련 설계는 정식 검토가 필요합니다.

## 5. 검증
스킬 인식, 로컬 Python 실행, CAD STEP 생성, 간이 응력 계산, 외부 네트워크 차단 상태에서 동작 검증.
본 가이드는 사내 에이전트 API에 맞춘 자동 연동 구현이 아닙니다. 실제 에이전트의 설치 형식 및 실행 권한은 사내 환경에서 확인해야 합니다.
