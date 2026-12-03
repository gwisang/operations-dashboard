# 운영 대시보드

GitHub Pages에서 실행할 수 있는 정적 HTML 대시보드입니다. index.html을 직접 열어도 동작합니다. 데이터 파일은 브라우저 메모리에서 처리합니다.

## 실제 데이터로 사용하기

1. SQLite 데이터 센터를 갱신합니다.
2. `python -B export_dashboard.py --database /path/to/realcoco.sqlite --output /path/to/private-folder`를 실행합니다. 기존 로컬 폴더 구조에서는 옵션을 생략할 수 있습니다.
3. 오프라인에서는 생성된 `Realcoco-Overview.html`을 엽니다. GitHub Pages에서는 `operation-data.json`을 선택합니다.

내보낸 HTML과 JSON에는 내부 운영 데이터가 포함됩니다. GitHub Pages에는 데이터가 비어 있는 index.html을 게시합니다. 추이에는 적재된 전 기간의 기준일별 집계가 포함되며, 상세 표는 최근 기준일의 분야별 상위 500행입니다. 품질 요약은 ZIP과 ZIP 내부 항목을 포함한 적재 목록 기준입니다.