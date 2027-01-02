# ARCLIGHT 2

브라우저에서 실행하는 1인칭 콕핏 3D 리얼 메카 오픈월드 게임입니다. Three.js로 만들었고, 소리는 CC0 실제 녹음을 편집해 만들고 일부는 아직 코드로 합성합니다.

- 실제 고도, 위성 사진, 도로와 건물 자료로 만든 대한민국과 지구 궤도
- 순서 없는 메인·서브 퀘스트 13개, 의뢰, 전초기지 11곳, 돌발 이벤트
- 크레딧으로 기체, 무장, 강화, 도색 구매
- 침수 항만전, 절벽전, 1대1 결투, 시뮬레이터 자유 비행

## 실행

```
python3 -m http.server 8000
```

브라우저에서 `http://localhost:8000` 을 엽니다. Three.js는 CDN에서 불러옵니다.

## 기본 조작

| 키 | 동작 |
| --- | --- |
| W A S D | 이동 |
| Space / Ctrl 또는 X | 상승 / 하강 (짧게 누르면 땅까지) |
| Shift | 짧게 회피, 길게 부스트 |
| 마우스 왼쪽 / 오른쪽 / 가운데 | 사격 / 다중 미사일 / 차지샷 |
| 1 2 또는 휠 | 주무장 바꾸기 |
| F / Tab | 검 / 변형 |
| Z | 탑승기 부르기, 내리기. 탄 채로 Shift를 누르고 있으면 초고속 비행 |
| B 또는 휠 클릭 | 헤드 발칸 (가까운 미사일은 자동 요격) |
| E | 상점, 퀘스트 시작, 대기권 돌파와 돌입 |
| C / V | 자유 시점 / 1인칭·3인칭 |
| M / T | 지도 / 탐색 |
| J K L | 왼쪽·가운데·오른쪽 화면 전환 |

키는 게임 안 설정에서 바꿀 수 있습니다.

## 폴더

- `js/` 게임 코드. 읽는 순서는 `index.html` 아래쪽에 있습니다
- `geo/` 지형, 위성 사진, 도시 자료
- `tests/` Playwright 자동 점검 (경로는 작업 환경 기준)
- `tools/build.py` 스크립트를 한 파일로 묶기, `tools/geo/` 지도 자료 만들기

## 자료 출처

- 고도: Mapzen Terrain Tiles
- 위성 사진: Copernicus Sentinel-2
- 건물, 도로, 물길, 행정구역: Overture Maps Foundation, OpenStreetMap contributors (ODbL)
- 가게 위치와 업종(geo/shops.bin): Overture Maps places 2026-12-16 (Meta·Microsoft 등 CDLA-Permissive-2.0, Foursquare Apache-2.0: Copyright 2024 Foursquare Labs, Inc. All rights reserved.). 상호는 쓰지 않으며 간판의 이름은 모두 지어낸 것
- 간판 글꼴: Pretendard, 검은고딕, 도현, 주아, 구기, 나눔고딕, 나눔명조, 함렡, 연성, 송명, 나눔손글씨 펜, 해바라기, 기랑해랑 (모두 SIL OFL 1.1)
- 지구 사진: NASA Blue Marble, Black Marble (three-globe, MIT)
