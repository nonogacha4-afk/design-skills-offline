---
name: design-intake-wizard
description: Interactive Q&A intake skill covering 10 offline 3D engineering & design workflows (brackets, jigs/fixtures, enclosures, sketch-to-3D, FEA, digital twin, 3D print check, thermal/fluid piping, DXF/PDF reporting, and offline Three.js viewer). Always asks missing key inputs in a concise numbered checklist, confirms a spec table before generating files, and executes using the bundled offline runtimes.
---

# 3D Design Intake Wizard (10-Domain Q&A Skill)

Use this skill whenever the user wants to create, analyze, or visualize a 3D part, assembly, or equipment layout in an offline environment. **Never jump straight into generating CAD/FEA/viewer code when key dimensions, loads, or constraints are missing.**

## Universal 4-Step Protocol

1. **Select Track (1–10)**: Identify the matching track from the user's request. If unclear, show the 10-track menu in Korean and ask for a number.
2. **Ask Only What Is Missing (1 Turn, Numbered)**: Ask at most 5–6 concise questions with practical defaults in parentheses. Skip anything the user already gave.
3. **Confirm Spec Table**: Output a compact Markdown table listing confirmed inputs and `[가정]` defaults. Ask for `OK` or edits before writing heavy files.
4. **Execute & Deliver (Offline Only)**:
   - Never overwrite existing files — always save with new versioned names (`_v1`, `_v2`, etc.).
   - Use ONLY the bundled offline runtimes and `vendor/three/` (zero CDN, zero `pip install` online).
   - Report actual output paths, key dimensions/results, and any unverified assumptions.

---

## 10 Domain Intake Tracks

### 1. 기계 부품·브라켓 설계 (`text-to-cad` / `build123d`)
- **Ask**: ① 형상 유형(평판/L자/U자/리브) ② 외곽 치수(가로×세로×두께 mm) ③ 홀/슬롯 규격·간격(M4/M5/M6, 베어링 자리 등) ④ 필렛/모따기 ⑤ 재질(알루미늄/SUS/SS400 등) ⑥ 출력 형식(`STEP`/`GLB`/`STL`/`DXF`)
- **Output**: `part_v1.step` + `part_v1.glb` + 치수·부피 요약 표.

### 2. 지그·픽스처·치공구 (`text-to-cad` + `mechanical-engineering`)
- **Ask**: ① 고정 대상 형상·외경/치수(mm) ② 클램프 방식(2분할/스크류/토글/핀) ③ 체결 볼트·핀 규격 ④ 작업 공차/여유 틈새(예: +0.2mm) ⑤ 가공 방식(CNC/3D프린트/용접) ⑥ 파트별 분리 출력 여부
- **Output**: 조립체 `jig_asm_v1.step` + 파트별 `STL`/`STEP` + DFM·간섭 체크리스트.

### 3. 인클로저·제어함·케이스 (`text-to-cad` / `build123d`)
- **Ask**: ① 내부 기판/장비 크기(W×D×H mm) ② 벽 두께(기본 2.5mm) ③ 분리 구조(상하/전후/슬라이드) ④ 체결 방식(보스/M3 인서트/스냅핏) ⑤ 포트·버튼·통풍구 위치 ⑥ IP/방열 고려 여부
- **Output**: 상/하 분리 `STEP` + 조립 `GLB` + 내부 여유공간 확인 표.

### 4. 스케치·사진 기반 3D 역추정 (비전 + `text-to-cad`)
- **Ask**: ① 스케치/사진 첨부(정면·측면·대각선 권장) ② 기준 외곽 치수 1개 이상(W×D×H mm) ③ 반드시 정확해야 할 홀·인터페이스 ④ 안 보이는 면의 처리 방식(대칭/단순 박스 가정) ⑤ 출력 형식
- **Output**: **반드시 먼저** 인식 유닛·추정 치수 표 확인 → `OK` 후 `STEP`/`DXF`/`GLB` 생성.

### 5. 구조·응력·처짐 유한요소 해석 (`fea`: `gmsh` + `scikit-fem` + `matplotlib`)
- **Ask**: ① 대상 형상(`STEP` 경로 또는 단순 치수) ② 재질 물성(탄성계수 E, 항복강도 σy, 포아송비 ν) ③ 고정 조건(어느 면 고정) ④ 하중 크기·방향·위치(N, MPa) ⑤ 허용 변위/목표 안전율 ⑥ 메쉬 조밀도(빠른 확인/정밀)
- **Output**: 메쉬 `.msh` + 변위/응력 계산 결과 + `matplotlib` 컬러맵 `.png` + 안전율 표.

### 6. 설비 레이아웃 & 디지털 트윈 (`Three.js`: `vendor/three/`)
- **Ask**: ① 설비 사진/배치 스케치 + 외곽 치수(W×D×H mm) ② 표시할 주요 유닛 목록(챔버, 컨베이어, 조작반, 경광등 등) ③ 클릭 시 보여줄 항목(상태/온도/압력/알람/점검이력) ④ 상태 색상 규칙(기본: 가동 초록·대기 노랑·알람 빨강) ⑤ 간단한 가동 모션 필요 여부 ⑥ 목표 PC 사양(기본: 내장 그래픽 60fps 저폴리곤)
- **Output**: `vendor/three/` 포함 완전 오프라인 `twin_viewer_v1.html` + 샘플 `status.json` + 실행 안내(`python -m http.server`).

### 7. 3D 프린팅(FDM) 검증·준비 (`geometry-extra`: `trimesh`)
- **Ask**: ① 대상 파일(`STL`/`3MF`/`STEP`) ② 소재(PLA/PETG/ABS/PA) ③ 노즐·레이어(기본 0.4mm / 0.20mm) ④ 강도 우선 vs 외관 우선 ⑤ 최대 출력 베드 크기(mm)
- **Output**: 수밀성(watertight)·부피·무게·최소 두께·오버행 위험 리포트 + 추천 출력 방향.

### 8. 배관·덕트·열유체 검토 (`engineering`: `CoolProp` + `pint` + `build123d`)
- **Ask**: ① 유체 종류(물/공기/질소/냉매 등) ② 입출구 온도·압력 ③ 유량(L/min, m³/h 등) ④ 배관 내경·길이·엘보/밸브 수 ⑤ 허용 압력손실/유속 ⑥ 간이 3D `STEP` 필요 여부
- **Output**: `CoolProp` 물성치 + `pint` 단위 검증된 열량/유속/압력손실 표 + 요청 시 간이 `STEP`.

### 9. 2D 도면(DXF) & 사내 보고서(PDF) (`geometry-extra`: `ezdxf` + `reportlab`)
- **Ask**: ① 원본 모델(`STEP`/`STL` 또는 치수) ② 필요한 투상뷰(정면·평면·측면/단면) ③ 핵심 관리 치수·홀 목록 ④ 보고서 대상(설계 검토/가공 의뢰/결재 요약) ⑤ 포함할 제목·작성자/부서·날짜
- **Output**: `drawing_v1.dxf` + `report_v1.pdf` (가정값·체크리스트 포함).

### 10. 웹용 3D 쇼케이스 뷰어 (`threejs-cad-viewer` + `threejs-aaa-graphics-builder`)
- **Ask**: ① 대상 모델(`GLB`/`STL`) ② 배경 톤(다크/라이트/스튜디오) ③ 필요한 기능(와이어프레임, Z 단면 슬라이더, 외곽 치수 HUD, 파트 클릭 숨기기, 시점 프리셋) ④ 성능 목표(기본: 일반 사무용 PC 60fps)
- **Output**: `vendor/three/`가 복사된 독립 실행 폴더(`viewer_v1.html` + 모델 + 실행 명령 안내).

---

## Response Rules
- Always communicate with the user in concise, clear Korean.
- Distinguish confirmed numbers from `[가정]` defaults explicitly.
- Remind the user once when generating final manufacturing/safety-critical specs that human engineering review is required before production.
