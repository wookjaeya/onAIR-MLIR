# Kairos — cFS 애플리케이션 간 자원 의존성의 컴파일러 기반 의미 분석

> **Compiler-Based Semantic Analysis of Inter-Application Resource Dependencies in the NASA Core Flight System**

이 디렉터리는 저장소 루트의 onAIR-MLIR 연구(메모리 admission)와 **분리된 별도 연구 공간**이다.
루트의 `EXPERIMENT_LOG.md`·`CHANGELOG.md`·`harness/`·`results/`는 이 연구의 것이 아니며, 이 연구의
레지스트리·계획·도구·산출물은 전부 `kairos/` 안에 있다. 연구 책임자가 2026-12-02에 1차 연구로 결정했다
(근거 문서: `docs/source/cFS_dependency_analysis_integrated_review_20261202.docx`, 원문 보존).

## 연구 질문

cFS의 직접적인 모듈(호출) 의존성만으로 표현하기 어려운 **애플리케이션 간 자원 의존성**을 어떻게
자동으로 식별할 수 있는가? — 공통 서비스(cFE/OSAL)의 자원을 매개로, **자원 식별자·동작·상태·사용
전제조건**을 결합해 실행 의존성을 추론한다. 이때 **단순한 자원 공유(association)** 와
**의미 의존성(semantic dependency)**, **필수 순서(required ordering)** 를 엄밀히 구분한다.

## 근거 문서가 못박은 것 (그대로 채택)

- cFS 의존성 분석 자체는 새 문제가 아니다(SAVE 2008, Design Rules 2009, Dyn-SAVE 2010, TASTE-cFS 2025 등).
  **LLVM/MLIR을 쓴다는 사실은 신규성이 아니다.** 신규성은 대상 범위·분석 알고리즘·실험 결과로 입증해야 한다.
- 자원을 공유한다고 순서가 필수인 것은 아니다. 실패 허용, 재시도, 초기 상태, 대체 생성자, 삭제·재생성을
  고려해야 하고, 정보가 부족하면 **오류로 단정하지 않고 Unknown/후보**로 보고한다.
- 구현 순서: **Clang/LLVM IR로 자원 식별 가능성을 먼저 입증**하고, 재사용성·다계층 의미 표현의 이점이
  실측될 때에만 MLIR 자원 Dialect를 검토한다.
- 첫 논문 = 자원 기반 의존성 **추출**, 후속 = 순서 위반 **검출**(trace 결합). 이 분리는 제안이며 확정이 아니다.
- 근거 문서의 선행연구 세부 수치(Design Rules의 45/46 불일치, TASTE-cFS 수치 등)는 **원문 대조 전에는
  인용하지 않는다**.

## 작업 규율 (루트 저장소의 규율을 이 공간에 그대로 적용)

1. **실험 1건 = 커밋 1건.** 실험 ID는 `K<n>`이고 `EXPERIMENT_LOG.md`에 등록한다.
2. **판정 기준은 측정 전에 커밋한다**(`docs/plans/K<n>_*.md`). 결과를 보고 기준을 고치지 않는다.
3. **정정은 철회하지 않고 덧붙인다.** 결함은 양방향으로 정의한다 — (A) 없는 관계·없는 식별자를
   만들어 내는 것(조작된 긍정)과 (B) 있는 호출 사이트·관계를 조용히 빠뜨리거나 정직한 입력을 거부하는 것.
   *"읽지 못했다"*를 *"없다"*로 적지 않는다.
4. **증거 등급을 적는다.** 정적 분석 결과는 결정론적이다. 정답 라벨이 사람 전문가의 것이 아니라
   독립 검토 에이전트의 것이면 **그렇게 적는다**.
5. **버전마다 `docs/EVIDENCE_K<n>_*.md`를 새로 만든다.** 기존 문서는 고쳐 쓰지 않는다(정오표 추가만).
6. **분석 대상은 고정한다.** `target/target_pin.json`이 번들 커밋과 서브모듈 24개의 커밋을 싣고,
   `target/verify_pin.py`가 불일치를 **오류**로 처리한다. 대상 소스는 저장소에 반입하지 않는다
   (공개 저장소에서 결정적으로 재취득 — `target/build_target.sh`).
7. **도구가 생산 경로보다 넓게/좁게 보는 범위를 적는다.** 모델에 없는 API, 간접 호출, 풀지 못한
   식별자는 전부 **집계해서 보고**한다(침묵하는 상한·침묵하는 누락 금지).

## 주장하지 않는 것 (현재)

- 의존성 추론의 정확도, 필수 순서, 순서 위반 검출 — **K1은 추출과 식별 가능성까지**다.
- 선행연구 대비 신규성 — 체계적 문헌고찰을 하지 않았다.
- MLIR Dialect — 미착수(조건부 후속).
- 실제 Task 실행 순서 — 정적 분석만으로 확정할 수 없다.

## 지도

```
kairos/
  README.md               ← 이 파일
  EXPERIMENT_LOG.md       ★ 실험 레지스트리 · 판정 이력 · 결함 원장 (가장 먼저 읽을 파일)
  docs/
    source/               연구 결정의 근거 문서 원문(.docx)과 추출 텍스트
    plans/                사전 고정 계획서 (측정 전 커밋)
    EVIDENCE_K*.md        실험별 근거 문서
  target/                 분석 대상 고정(pin) · 취득/빌드 레시피 · pin 검증기
  model/                  cFE/OSAL 공통 API 의미 모델 (버전 관리)
  tools/                  bitcode 생성 · LLVM pass · 집계기 · 대조 도구
  results/                실험 산출물 (생성기 산출물은 직접 편집 금지)
```

## 환경 (재구축 순서)

```bash
apt-get install -y clang-18 llvm-18-dev            # LLVM 18.1.3 (pass 플러그인 빌드에 dev 헤더 필요)
bash kairos/target/build_target.sh                 # 대상 취득·pin 검증·native_std 빌드 (~/kairos-bench/cFS)
```
