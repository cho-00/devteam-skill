# devteam

설계안이 완성된 뒤, 그 설계안대로 끝까지 개발하게 하는 AI 코딩 스킬이다. 개발할 때 가장 많이 쓴다.

## 왜 만들었나

AI에게 큰 작업을 한 번에 맡기면 어디까지 됐는지 알기 어렵고, 원하지 않은 변경이 섞여도 되돌리기 힘들다.
그래서 작업을 되돌릴 수 있는 크기로 나누고, 중요한 지점마다 사람이 확인하게 했다.

## 흐름

1. 설계안을 **차수(1차~N차)** 로 나눈다. 차수 하나는 따로 되돌릴 수 있는 기능 하나다.
2. 차수마다 설계와 인수 테스트 시나리오를 먼저 내고 **승인**을 받는다.
3. 작은 단위로 구현하고 테스트한다.
4. 코드를 쓰지 않은 **검토 서브에이전트**와 코드 리뷰로 결함을 찾는다.
5. 사용자가 확인하고 승인하면 기능 단위로 커밋한다.

## 안전장치

- push는 사람이 직접 한다. Claude Code에서는 hook이 `git push`를 막는다.
- 테스트를 지우거나 기대값을 바꿔 통과시키지 않는다.
- `.env`와 토큰 파일을 열지 않는다.
- 해석이 갈리면 추측하지 않고 선택지로 묻는다.

## 사용

| 입력 | 동작 |
|---|---|
| `/devteam 설계안.md` | 설계안을 차수로 나누고 시작 |
| `/devteam 설계안.md 2차` | 2차 진행 |
| `/devteam 현황` | 어디까지 했는지 보고 |
| `/devteam 병합` | 나눠서 진행한 차수를 합침 |

## 설치 (Windows PowerShell)

Claude Code:

```powershell
git clone https://github.com/cho-00/devteam-skill.git "$HOME\.claude\skills\devteam"
```

Codex, Gemini CLI, VS Code Copilot(함께 쓰는 폴더):

```powershell
git clone https://github.com/cho-00/devteam-skill.git "$HOME\.agents\skills\devteam"
```

폴더 이름은 반드시 `devteam`이어야 한다. 스킬 이름과 다르면 읽지 못하는 도구가 있다.

push 차단은 설치 뒤 [setup.md](setup.md)대로 한 번 등록해야 동작한다. Claude Code용 hook은 Python 3이 필요하다.

## 다른 AI 도구에서 쓰기

여러 도구가 함께 쓰는 공개 형식 [Agent Skills](https://agentskills.io/specification)(`SKILL.md`)로 만들었다.

| 도구 | 부르는 법 |
|---|---|
| Claude Code, VS Code Copilot | `/devteam` |
| Codex | `$devteam` |
| Gemini CLI | "devteam 스킬을 써 줘"라고 말한다 |

Plan mode나 서브에이전트처럼 도구마다 다른 기능은 [SKILL.md](SKILL.md)의 "실행 환경" 표에 대신할 방법을 적었다.

내가 실제로 쓰는 환경은 Claude다. 다른 도구는 공식 문서의 형식에 맞췄고, 직접 실행해 확인하지는 않았다.

## 파일

| 파일 | 내용 |
|---|---|
| [SKILL.md](SKILL.md) | 작업 규칙 |
| [setup.md](setup.md) | 처음 한 번 하는 준비 |
| [agents/devteam-reviewer.md](agents/devteam-reviewer.md) | 읽기 전용 검토 서브에이전트 |
| [agents/openai.yaml](agents/openai.yaml) | Codex 설정(직접 부를 때만 실행) |
| [hooks/devteam_hook.py](hooks/devteam_hook.py) | Claude Code용 push 차단 hook. `--selftest`로 확인 |

현황 보고의 "5칸 형식"은 내 개인 설정의 답변 형식이다. 없으면 자기 형식에 맞게 고쳐 쓴다.
