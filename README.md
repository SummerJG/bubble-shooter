# bubble-shooter

당겨서 쏘는 과일 버블 슈터. `index.html` 하나만 열면 실행됩니다(인터넷 연결 없이도 됨).

| 위치 | 내용 |
|---|---|
| `index.html` | 완성된 게임. 그림과 글꼴이 모두 들어 있음 |
| `assets/` | 누끼 딴 이미지. [목록 보기](assets/README.md) |
| `src/original.png` | 원본 이미지 |
| `src/index.html` | 그림을 넣기 전의 코드. 고칠 때는 이 파일을 고침 |
| `src/fonts/` | 송명, Lobster (SIL OFL 1.1) |
| `tools/cut_assets.py` | 원본에서 누끼를 다시 따기 |
| `tools/build.py` | `src/index.html`과 `assets/`를 합쳐 `index.html` 만들기 |

에셋 그림을 바꾸려면 `assets/`의 PNG를 같은 이름으로 덮어쓰고 `python3 tools/build.py`를 실행합니다.
