# Optical Illusion Video

[![Release](https://img.shields.io/github/v/release/shines77/optical-illusion-videos-releases?label=release&color=111111)](https://github.com/shines77/optical-illusion-videos-releases/releases/latest) [![Stars](https://img.shields.io/github/stars/shines77/optical-illusion-videos?style=flat&color=111111)](https://github.com/shines77/optical-illusion-videos/stargazers)  [![License](https://img.shields.io/badge/license-MIT-111111)](LICENSE)<br>

| [简体中文](README.md) | [繁體中文](README.zh-TW.md) | [English](README.en.md) | [Français](README.fr.md) | [Español](README.es.md) | [Deutsch](README.de.md) | [Русский](README.ru.md) | [Ελληνικά](README.el.md) | [العربية](README.ar.md) | [日本語](README.ja.md) | 한국어 | [Tiếng Việt](README.vi.md) |

**동영상을 일시 정지하면 달리던 개가 사라집니다.** Optical Illusion Video는 움직임으로 형체를 드러내는 영상과 가현 운동, 회전 방향의 역전, 원근, 색상, 무늬를 이용한 착시를 만드는 AI 에이전트용 스킬입니다. 중국어판과 영어판의 버전은 모두 `1.0.0`입니다.

**[달리는 개의 원본 영상을 재생한 다음 일시 정지해 보세요](skills/optical-illusion-video-en/examples/running-dog.mp4)**

재현 영상에서는 색이 있는 짧은 선이 개의 뼈대를 따라 움직이고 배경은 왼쪽으로 흐릅니다. 두 영역의 색상, 크기, 밀도 분포는 비슷합니다. 함께 움직이는 선들이 개의 윤곽을 드러내고, 영상을 멈추면 이 단서가 사라집니다.

## 시작하기

[简体中文 · optical-illusion-video](skills/optical-illusion-video/SKILL.md) · [English · optical-illusion-video-en](skills/optical-illusion-video-en/SKILL.md)

언어 팩을 하나 선택하세요. 에이전트에게 해당 `SKILL.md`를 읽도록 요청하거나 스킬 폴더 전체를 앱의 스킬 디렉터리에 복사하세요. Codex에서는 `~/.codex/skills/`를 사용합니다. 스크립트와 참고 자료, 예제를 함께 보관하세요.

에이전트에게 설치를 요청할 수도 있습니다.

```text
https://github.com/shines77/optical-illusion-video/tree/master/skills/optical-illusion-video-en 에 있는 스킬을 현재 저장소 또는 작업 공간에 설치해 주세요.
```

스킬을 지원하는 세션에서 다음과 같이 요청해 보세요.

```text
$optical-illusion-video-en
달리는 말을 주제로 화면비 16:9, 1080p, 초당 60프레임, 길이 15초의 MP4 동영상을 만들어 주세요.
```

스킬 이름만 입력해도 됩니다. 에이전트가 **효과와 동작, 영상 사양, 이미지 생성 도구와 모델**을 묻고 참고 영상과 선택지를 보여 준 뒤 작품명과 버전을 확인합니다. MCP나 다른 스킬을 지정하거나 이미지 생성을 생략할 수 있습니다. 동작을 먼저 검토하려면 “뼈대 스토리보드를 먼저 보여 주고 승인 후 렌더링해 주세요”라고 덧붙이세요.

## 뼈대 스토리보드에서 완성 영상까지

달리는 말 예제의 v3는 각 뼈의 로컬 좌표에 선을 고정합니다. v4는 뼈 길이를 고정하고 역운동학과 발굽 접지 제약을 적용합니다. 아래 스토리보드는 실제 렌더링과 같은 자세 계산 함수를 사용합니다. 청록색은 가까운 쪽, 주황색은 먼 쪽, 흰색은 척추와 꼬리입니다. 한 주기를 검토한 다음 텍스처를 연결하고 짧은 테스트 영상과 최종 결과를 확인합니다.

[v3 뼈대와 로컬 텍스처](skills/optical-illusion-video-en/references/skeletal-animation.md) · [v4 스토리보드와 발굽 접지](skills/optical-illusion-video-en/references/gallop-v4.md)

![v4 스토리보드와 발굽 접지](skills/optical-illusion-video-en/examples/vanishing-gallop-v4/rig-board.png)

Python 3.10 이상, NumPy, OpenCV, FFmpeg, ffprobe, libx264가 필요합니다. 저장소 루트에서 다음 명령을 실행하면 파일을 쓰지 않고 의존성과 다음 버전 번호를 확인합니다. `--check-only`를 빼면 누락된 구성 요소의 설치를 시도합니다.

```sh
python -B skills/optical-illusion-video-en/scripts/preflight.py --check-only
python -B skills/optical-illusion-video-en/scripts/version.py vanishing-dog
```

## 출력 및 버전 관리

작품별로 `output/{video_title}/`에 저장합니다. 소재, 재실행용 스크립트, 테스트 영상, 진단 결과는 `v1`부터 버전별로 보관합니다. 아래는 로컬 출력 예시입니다. 생성된 영상과 제작 이력은 저장소에 포함되지 않습니다.

```text
output/vanishing-dog/
├── assets/v1/
├── source/v1/
├── analysis/v1/
└── vanishing-dog-v1.mp4
```

## 프로젝트 저장소

- `GitHub` [https://github.com/shines77/optical-illusion-video](https://github.com/shines77/optical-illusion-video)
- `Gitee` [https://gitee.com/shines77/optical-illusion-video](https://gitee.com/shines77/optical-illusion-video)

## 라이선스

[shines77](mailto:gz_shines@msn.com)의 프로젝트이며 [MIT 라이선스](LICENSE)를 따릅니다.
