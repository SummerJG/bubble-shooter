# bubble-shooter

당겨서 쏘는 과일 버블 슈터. `index.html` 하나만 열면 실행됩니다(인터넷 연결 없이도 됨).

| 위치 | 내용 |
|---|---|
| `index.html` | 완성된 게임. 그림과 글꼴이 모두 들어 있음 |
| `manifest.webmanifest`, `sw.js`, `icons/` | 휴대폰 설치(홈 화면 추가)와 오프라인 실행용. 웹 주소로 열 때만 쓰임 |
| `assets/` | 게임 그림. [목록 보기](assets/README.md) |
| `src/received/` | 받은 원본 이미지 |
| `src/index.html` | 그림을 넣기 전의 코드. 고칠 때는 이 파일을 고침 |
| `src/fonts/` | Lobster (SIL OFL 1.1) |
| `tools/make_assets.py` | 받은 원본을 `assets/`로 정리하기 |
| `tools/build.py` | `src/index.html`과 `assets/`를 합쳐 `index.html` 만들기 |

에셋 그림을 바꾸려면 `assets/`의 PNG를 같은 이름으로 덮어쓰고 `python3 tools/build.py`를 실행합니다.

스테이지는 `src/index.html` 위쪽의 `LEVELS`에서 고칩니다. 처음부터 열려 있는 수는 `OPEN_STAGES`(기본 10)이고, 50으로 바꾸면 모두 열립니다.
