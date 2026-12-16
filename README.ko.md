# Optical Illusion Video

[![Release](https://img.shields.io/github/v/release/shines77/optical-illusion-video?label=release&color=111111)](https://github.com/shines77/optical-illusion-video/releases/latest) [![Stars](https://img.shields.io/github/stars/shines77/optical-illusion-video?style=flat&color=111111)](https://github.com/shines77/optical-illusion-video/stargazers)  [![License](https://img.shields.io/badge/license-MIT-111111)](LICENSE)<br>

| [简体中文](README.md) | [繁體中文](README.zh-TW.md) | [English](README.en.md) | [Français](README.fr.md) | [Español](README.es.md) | [Deutsch](README.de.md) | [Русский](README.ru.md) | [Ελληνικά](README.el.md) | [العربية](README.ar.md) | [日本語](README.ja.md) | 한국어 | [Tiếng Việt](README.vi.md) |

**동영상을 일시 정지하면 달리던 개가 사라집니다.** Optical Illusion Video는 움직임으로 형체를 드러내는 영상과 가현 운동, 회전 방향의 역전, 원근, 색상, 무늬를 이용한 착시를 만드는 AI 에이전트용 스킬입니다. 중국어판과 영어판의 버전은 모두 `1.0.0`입니다.

**[달리는 개의 원본 영상을 재생한 다음 일시 정지해 보세요](examples/GPT-6.3-Astra-running-dog.mp4)**

재현 영상에서는 색이 있는 짧은 선이 개의 뼈대를 따라 움직이고 배경은 왼쪽으로 흐릅니다. 두 영역의 색상, 크기, 밀도 분포는 비슷합니다. 함께 움직이는 선들이 개의 윤곽을 드러내고, 영상을 멈추면 이 단서가 사라집니다.

## 시작하기

[简体中文 · optical-illusion-video](skills/optical-illusion-video/SKILL.md) · [English · optical-illusion-video-en](skills/optical-illusion-video-en/SKILL.md)

언어 팩을 하나 선택하세요. 에이전트에게 해당 `SKILL.md`를 읽도록 요청하거나 스킬 폴더 전체를 앱의 스킬 디렉터리에 복사하세요. Codex에서는 `~/.codex/skills/`를 사용합니다. 스크립트와 참고 자료, 예제를 함께 보관하세요.

두 스킬은 작업 공간의 `examples/` 폴더에 있는 [원본 영상](skills/optical-illusion-video-en/examples/running-dog.md)을 공유합니다. 처음 사용할 때 파일 크기와 SHA-256을 확인합니다. 전체 저장소를 복제했다면 오프라인에서도 사용할 수 있습니다. 파일이 없으면 인증 없이 원본을 내려받습니다. 중국어 간체 요청은 Gitee부터, 그 밖의 요청은 GitHub부터 시도하고 실패하면 다른 사이트로 전환합니다. Python으로 다운로드를 세 번 시도해 모두 실패한 경우에만 스크립트가 curl을 사용할 수 있는지 확인합니다. curl이 없으면 설치를 시도한 뒤 curl로 두 사이트에서 같은 순서로 다운로드를 다시 시도합니다. 그래도 다운로드할 수 없으면 에이전트가 두 저장소의 `examples/` 폴더 링크와 파일을 저장할 경로를 안내합니다. 두 폴더 중 하나를 열고 `GPT-6.3-Astra-running-dog.mp4`를 선택해 영상을 내려받으세요.

에이전트에게 설치를 요청할 수도 있습니다.

```text
https://github.com/shines77/optical-illusion-video/tree/master/skills/optical-illusion-video-en 에 있는 스킬을 현재 저장소 또는 작업 공간에 설치해 주세요.
```

스킬을 지원하는 세션에서 다음과 같이 요청해 보세요.

```text
$optical-illusion-video-en
달리는 말을 주제로 화면비 1:1, 해상도 1080x1080, 초당 60프레임, 길이 15초의 MP4 동영상을 만들어 주세요.
```

스킬 이름만 입력해도 됩니다. 에이전트가 **효과와 동작, 영상 사양, 이미지 생성 도구와 모델, 배경 음악 제작 방식**을 묻고 참고 영상과 선택지를 보여 준 뒤 작품명과 버전을 확인합니다. MCP나 다른 스킬을 지정하거나 이미지 생성을 생략할 수 있습니다. 동작을 먼저 검토하려면 “뼈대 스토리보드를 먼저 보여 주고 승인 후 렌더링해 주세요”라고 덧붙이세요.

## 게시할 플랫폼에 맞는 화면비와 음악

X(트위터, x.com), 더우인(Douyin), TikTok, 샤오홍슈(Xiaohongshu) 등의 모바일 피드에 이런 착시 영상을 게시할 때는 **1:1** 정사각형 화면을 권장합니다. X는 PC에서도 게시물 영역의 폭이 제한되어 있어 정사각형 화면에서 달리는 동물이 더 크게 보입니다. 비리비리(Bilibili, bilibili.com)처럼 주로 PC로 시청하는 이용자를 대상으로 한다면 **16:9** 가로 화면을 권장합니다.

에이전트가 음악을 만들면 먼저 각 곡을 처음부터 끝까지 들어볼 수 있습니다. 승인한 곡만 영상에 추가합니다. 오디오 트랙이 없는 영상을 받아 직접 음악을 넣어도 됩니다.

AAC · [달리는 개](examples/vanishing-dog-square-v1.aac) · [질주하는 말](examples/vanishing-gallop-square-v1.aac) · [음악 제작 가이드](skills/optical-illusion-video-en/references/bgm.md)

[다운로드 안내](skills/optical-illusion-video-en/examples/running-dog.md)에 따라 `--asset bgm`으로 AAC 두 곡을 받습니다. 에이전트가 음악을 만들 때는 사전 점검에 `--with-audio`를 추가해 AAC 인코더를 확인합니다. 예시 음원의 v1은 영상 버전과 별개입니다.

박자가 뚜렷하고 경쾌한 배경 음악(BGM)을 선택하세요. 개의 발이나 말발굽이 땅에 닿는 순간을 강박에 맞추고 반복 재생 시에도 박자가 자연스럽게 이어지도록 하세요.

## 뼈대 스토리보드에서 완성 영상까지

[달리는 개 v5](skills/optical-illusion-video-en/references/running-dog.md)는 v4의 골격을 유지하고 끝이 비스듬한 붓 자국을 사용합니다. [달리는 말 v5](skills/optical-illusion-video-en/references/gallop-v5.md)는 38개 부위에 개별 텍스처를 적용하고 가까운 쪽 다리가 어깨와 엉덩이를 덮도록 합니다. 발굽이 땅에 닿을 때 배경과의 상대 이동량을 기준으로 각 발굽의 텍스처 영역을 골라 고정합니다. 두 예제는 각각 독립적으로 재현하고 검증할 수 있습니다.

기본적으로 영상이 끊김 없이 반복됩니다. 속도와 길이를 동시에 맞출 수 없으면 에이전트가 선택 가능한 길이와 속도 변경 폭을 제시합니다. [개 v4 스토리보드](skills/optical-illusion-video-en/examples/vanishing-dog-v4/rig-board.png)는 v5에서도 사용합니다. 180프레임의 동작을 15초 동안 다섯 번 반복합니다. 31개 부위에 각기 다른 텍스처를 입히고 경계만 부드럽게 처리합니다. 외곽선, 내부 겹침, 일시 정지 시 이음새, 디코딩 후 처음과 끝의 연결을 따로 확인하세요.

달리는 말 예제의 v3는 각 뼈의 로컬 좌표에 선을 고정합니다. v4는 뼈 길이를 고정하고 역운동학과 발굽 접지 제약을 적용합니다. 아래 스토리보드는 실제 렌더링과 같은 자세 계산 함수를 사용합니다. 청록색은 가까운 쪽, 주황색은 먼 쪽, 흰색은 척추와 꼬리입니다. 한 주기를 검토한 다음 텍스처를 연결하고 짧은 테스트 영상과 최종 결과를 확인합니다.

[v3 뼈대와 로컬 텍스처](skills/optical-illusion-video-en/references/skeletal-animation.md) · [v4 스토리보드와 발굽 접지](skills/optical-illusion-video-en/references/gallop-v4.md)

![말 v5 스토리보드와 레이어 순서](skills/optical-illusion-video-en/examples/vanishing-gallop-v5/rig-board.png)

Python 3.10 이상, NumPy, OpenCV, FFmpeg, ffprobe, libx264가 필요합니다. 저장소 루트에서 다음 명령을 실행하면 파일을 쓰지 않고 의존성과 다음 버전 번호를 확인합니다. `--check-only`를 빼면 누락된 구성 요소의 설치를 시도합니다.

```sh
python -B skills/optical-illusion-video-en/scripts/preflight.py --check-only
python -B skills/optical-illusion-video-en/scripts/version.py vanishing-dog
```

## 출력 및 버전 관리

[작품 목록](output/README.md)에서 [말](output/vanishing-gallop/README.md)과 [개](output/vanishing-dog/README.md)의 버전별 프롬프트, 설정 및 재현 명령을 확인하세요. 보관된 스크립트로 이전 버전을 재현하거나 프롬프트를 수정하고 새 번호로 변형을 만드세요. [두 번째 프로젝트 프롬프트](docs/reverse-prompt.md#v2)는 스토리보드부터 두 언어의 스킬 제작까지 중국어와 영어로 설명하며 초판도 보존합니다.

Git은 목록, README, 각 버전의 소스 코드, 필수 매개변수와 선별한 스토리보드를 관리합니다. 완성 영상, 시험 영상, 캐시와 다시 만들 수 있는 자료는 로컬에 둡니다. 저장소를 복제한 뒤에는 `source/vN/`을 기준으로 다음 번호를 정합니다. 승인된 스토리보드로 작업을 이어갈 때는 기존 번호를 유지합니다.

```text
output/
├── README.md
└── vanishing-dog/
    ├── README.md
    ├── source/v1/
    ├── analysis/v1/rig-board.png
    ├── assets/v1/                 (필요시 생성)
    └── vanishing-dog-v1.mp4       (로컬 영상)
```

## 프로젝트 저장소

- `GitHub` [https://github.com/shines77/optical-illusion-video](https://github.com/shines77/optical-illusion-video)
- `Gitee` [https://gitee.com/shines77/optical-illusion-video](https://gitee.com/shines77/optical-illusion-video)

## 라이선스

[shines77](mailto:gz_shines@msn.com)의 코드와 문서에는 [MIT 라이선스](LICENSE)가, 두 AAC 파일에는 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 라이선스가 적용됩니다. 참고용 MP4의 모든 권리는 원 권리자에게 있으며 이 프로젝트는 별도의 사용 허가를 부여하지 않습니다.

[미디어 이용 조건](examples/README.md) · [변경 이력](CHANGELOG.md)
