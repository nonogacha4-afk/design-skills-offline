# Design Skills Offline
사내 LLM 및 자체 에이전트용 독립 스킬 번들 제작 도구. Windows x64 / CPython 3.12는 런타임 빌드 기준이며 특정 에이전트 제품은 필요하지 않다.

**현재 상태:** 수집·설치 스크립트. 원본/바이너리를 실제 수집한 ZIP만 폐쇄망 설치에 사용할 수 있다.
이 저장소의 Code → Download ZIP은 제작 도구이며 완성된 런타임이 아니다.

## 원본
- mattpocock/skills
- obra/superpowers
- nextlevelbuilder/ui-ux-pro-max-skill
- BaratiLab/mechanical-engineering-skills
- earthtojake/text-to-cad
- almightyshui/Mechanical-AI-Skill (Community)

## 인터넷 연결 Windows PC에서 준비
Python 3.12 x64, Git, Node.js LTS 설치 후:
```powershell
py -3.12 kit.py prepare --with-runtime
```
생성된 design-skills-offline.zip의 SHA-256을 별도 기록한다. 원본의 commit SHA와 라이선스가 번들에 기록된다.
UI/UX CLI는 온라인 준비 단계에서만 실행된다. 제3자 코드와 라이선스를 검토한 뒤 실행한다.

## 폐쇄망 PC
Python 3.12 x64를 승인된 설치 파일로 설치한다. ZIP을 풀고 내부 폴더로 이동:
```powershell
py -3.12 kit.py verify
py -3.12 kit.py install --target D:/CompanyAgent/skills --dry-run
py -3.12 kit.py install --target D:/CompanyAgent/skills
py -3.12 runtime.py install engineering --env-root D:/CompanyAgent/runtime
```
위 경로는 예시다. 사내 에이전트가 직접 설치할 경우 packs/ 아래 SKILL.md가 포함된 폴더 전체를 등록한다. --target 생략 시 번들 외부의 design-skills-installed/skills로 복사한다. [사내 에이전트 통합 가이드](INTERNAL_AGENT.md)
개별 패키지: --pack mechanical-engineering (반복 가능).
휠 환경은 --env-root 아래 그룹별 생성된다. 생략 시 사용자 홈의 .design-skills/envs에 생성된다. 에이전트에서 해당 Python 또는 CAD CLI 경로를 명시해야 한다.
기존 스킬/가상환경 덮어쓰기 금지. 실제 실행 시 사내 방화벽에서 외부 통신을 차단하고 에이전트의 자동 업데이트 및 텔레메트리를 비활성화한다.
Superpowers 시각화 companion 등 외부 연결 기능은 사용하지 않는다. Matt Pocock 설정은 로컬 파일 이슈 트래커를 선택한다.

## 별도 반입 및 한계
Python 설치 파일, FreeCAD, CalculiX, OpenFOAM, Blender, Node.js, Git, 브라우저/모델 가중치 및 유료 CAD/CAE는 이 제작 도구에 포함되지 않는다.
공식 바이너리와 모델은 회사 반입 정책/라이선스 확인 후 별도 반입. Mechanical AI는 Community만 포함. Text-to-CAD는 upstream CLI의 정확한 배포 버전 확인이 필요하다.
CAD/CAE 환경과 에이전트별 플러그인 통합은 실장비 테스트 필요. 스킬 파일 설치와 모든 기능의 오프라인 실행은 별개이다.
