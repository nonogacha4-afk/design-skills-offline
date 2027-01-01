# Design Skills Offline — 사내 에이전트용

## 사용자는 세 단계만 수행
1. GitHub Actions의 성공한 Build offline bundle 실행에서 Artifacts ZIP을 받는다. 내부 design-skills-offline.zip을 반입한다.
2. 사내 에이전트가 접근 가능한 폴더에 압축을 해제한다.
3. 사내 에이전트에 "이 폴더의 스킬을 설치해: <절대 경로>"라고 요청한다.

에이전트는 AGENTS.md를 진입점으로 bundle.json, catalog.json, SHA256.json을 확인하고 자체 설치 기능으로 설치한다. 설치 결과와 누락 의존성을 보고한다.
Code → Download ZIP은 제작 도구이며 완성 배포 파일이 아니다.
실행 환경은 Windows x64 / Python 3.12 기준으로 준비한다. Python 설치본 및 독립 CAD/CAE 프로그램은 별도 반입 필요.

## 원본
- mattpocock/skills
- obra/superpowers
- nextlevelbuilder/ui-ux-pro-max-skill
- BaratiLab/mechanical-engineering-skills
- earthtojake/text-to-cad
- almightyshui/Mechanical-AI-Skill (Community)
- offline `three@0.188.0` (`vendor/three/`) + Three.js·3D 제작 스킬(`design-intake-wizard`, `threejs-cad-viewer`, `threejs-aaa-graphics-builder`, `threejs-debug-profiler`, `threejs-game-ui-designer`)

## 인터넷 연결 Windows PC에서 준비
Python 3.12 x64, Git, Node.js LTS 설치 후:
```powershell
py -3.12 kit.py prepare --with-runtime
```
생성된 design-skills-offline.zip의 SHA-256을 별도 기록한다. 원본의 commit SHA와 라이선스가 번들에 기록된다.
UI/UX CLI는 온라인 준비 단계에서만 실행되며, Codex 형식으로 생성한 일반 SKILL.md 폴더를 사내 에이전트에 등록한다. Codex 자체는 필요 없다. 제3자 코드와 라이선스를 검토한 뒤 실행한다.

## 폐쇄망 PC
Python 3.12 x64를 승인된 설치 파일로 설치한다. ZIP을 풀고 내부 폴더로 이동:
```powershell
py -3.12 kit.py verify
py -3.12 kit.py install --target D:/CompanyAgent/skills --dry-run
py -3.12 kit.py install --target D:/CompanyAgent/skills
py -3.12 runtime.py install uv-tools --env-root D:/CompanyAgent/runtime
py -3.12 runtime.py install text-to-cad --env-root D:/CompanyAgent/runtime
py -3.12 runtime.py install engineering --env-root D:/CompanyAgent/runtime
py -3.12 runtime.py install fea --env-root D:/CompanyAgent/runtime
```
위 경로는 예시다. `uv-tools`는 `uv`, `setuptools`, `wheel` 오프라인 휠을 포함하며, `text-to-cad`는 로컬 검증 버전(`cad==0.11.25`, `build123d==0.13.0`, `cadquery-ocp-novtk==8.0.1.1.0`, `ezdxf`, `lib3mf`, `threejs-materials`, `bd-materials`)으로 고정되어 있다. `engineering`은 `cadquery==2.8.0` + `cadquery-ocp==7.9.3.1.1` 호환 조합으로 고정되어 있다. 사내 에이전트가 직접 설치할 경우 packs/ 아래 SKILL.md가 포함된 폴더 전체를 등록한다. --target 생략 시 번들 외부의 design-skills-installed/skills로 복사한다. [사내 에이전트 통합 가이드](INTERNAL_AGENT.md)
개별 패키지: --pack mechanical-engineering (반복 가능).
휠 환경은 --env-root 아래 그룹별 생성된다. 생략 시 사용자 홈의 .design-skills/envs에 생성된다. 에이전트에서 해당 Python 또는 CAD CLI 경로를 명시해야 한다.
기존 스킬/가상환경 덮어쓰기 금지. 실제 실행 시 사내 방화벽에서 외부 통신을 차단하고 에이전트의 자동 업데이트 및 텔레메트리를 비활성화한다.
Superpowers 시각화 companion 등 외부 연결 기능은 사용하지 않는다. Matt Pocock 설정은 로컬 파일 이슈 트래커를 선택한다.

## 별도 반입 및 한계
Python 설치 파일, FreeCAD, CalculiX, OpenFOAM, Blender, Node.js, Git, 브라우저/모델 가중치 및 유료 CAD/CAE는 이 제작 도구에 포함되지 않는다.
공식 바이너리와 모델은 회사 반입 정책/라이선스 확인 후 별도 반입. Mechanical AI는 Community만 포함. Text-to-CAD는 upstream CLI의 정확한 배포 버전 확인이 필요하다.
CAD/CAE 환경과 에이전트별 플러그인 통합은 실장비 테스트 필요. 스킬 파일 설치와 모든 기능의 오프라인 실행은 별개이다.
