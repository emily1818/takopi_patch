# 타코피 (Pixel Agents) — 사용 / 문제해결 가이드

Claude Code 세션을 분홍 문어 "타코피" 캐릭터로 사무실 화면에 띄우는 도구.

## 자동으로 어떻게 도는가
- `~/.claude/settings.json`의 **SessionStart 훅**이 클로드 켤 때:
  1. `start-takopi.sh` 실행 → 포트 3100에 서버 기동(이미 떠 있으면 건너뜀)
  2. `claude-hook.js` 실행 → 이 세션을 서버에 등록 → 타코피 등장
- 그 외 모든 이벤트(PreToolUse/Stop 등) 훅도 `claude-hook.js`로 연결돼 있어 표정/애니메이션이 갱신됨.
- `~/.pixel-agents/config.json`의 `standalone.watchAllSessions=true` → **여러 창 = 여러 타코피**. 창 닫으면 그 타코피도 사라짐.

> ⚠️ 훅은 클로드가 **켜지는 순간** 로딩됨. 그래서 **이 설정을 깔기 전부터 열려있던 창**은 타코피가 안 뜸 → 그 창을 새로 켜야 함.
> ⚠️ 실행 중인 클로드가 가끔 settings.json을 자기 메모리값으로 덮어써서 SessionStart의 start-takopi.sh가 사라질 수 있음 → 그럴 땐 이 줄을 다시 추가하거나 클로드 재시작/`/hooks` 한 번 열기.

## 화면 보기
- VS Code 포트포워딩(PORTS 탭에서 3100 forward) 후 브라우저: **http://localhost:3100**
- 변화가 안 보이면 **하드 새로고침** (Ctrl+Shift+R)
- 캐릭터 미리보기: http://localhost:3100/char0.png ~ char4.png , /takopi-lineup.png

## 안 뜰 때 수동 실행 (복붙)
```bash
# 1) 서버 수동 기동 (이미 떠 있으면 아무 일 안 함)
bash ~/.pixel-agents/start-takopi.sh

# 2) 살아있는지 확인 → {"status":"ok"} 나오면 정상
curl -s http://127.0.0.1:3100/api/health

# 3) 그래도 화면에 안 뜨면: 서버 재시작
pkill -f 'dist/c[l]i\.js'; rm -f ~/.pixel-agents/server.json
bash ~/.pixel-agents/start-takopi.sh
```
서버 재시작 후엔 각 클로드 창에서 한 번 입력하면 그 세션 타코피가 다시 등록됨.

## 캐릭터(스프라이트) 다시 만들기
디자인은 `~/pixel-agents/scripts/make-takopi.py`에서 생성. 색/표정은 파일 상단 색상상수와 `face_*`/`acc_*` 함수에서 수정.
```bash
cd ~/pixel-agents && source .venv/bin/activate
python scripts/make-takopi.py
# dist에 반영(서버가 dist에서 서빙)
cp -f webview-ui/public/assets/characters/char_*.png dist/assets/characters/
cp -f webview-ui/public/assets/characters/char_*.png dist/webview/assets/characters/
# 스프라이트는 서버 부팅 때 캐싱 → 바꾼 거 보이게 하려면 서버 재시작 필수
pkill -f 'dist/c[l]i\.js'; rm -f ~/.pixel-agents/server.json; bash ~/.pixel-agents/start-takopi.sh
```
현재 5종: char_0 기본 · char_1 🌹꽃 · char_2 💗볼하트 · char_3 😢우는(>3<) · char_4 ⚡번개.

## 디자인 되돌리기
- 직전 스냅샷으로: `cp ~/.pixel-agents/sprite-backup/char_*.png ~/pixel-agents/webview-ui/public/assets/characters/` 후 위 "다시 만들기"의 dist 복사+재시작.
- 완전 원본(꾸미기 전)으로: `cd ~/pixel-agents && git checkout -- scripts/make-takopi.py webview-ui/public/assets/characters/char_0.png && rm -f webview-ui/public/assets/characters/char_{1,2,3,4}.png`

## 클로드한테 시키는 프롬프트 (안 될 때 그냥 이렇게 말하면 됨)
- "타코피 실행해줘" / "타코피 안 보여, 서버 재시작하고 내 세션 등록해줘"
- "타코피 5종 사진 보여줘" (localhost:3100/char0.png 식 URL로 만들어줌)
- "타코피 char_N 디자인 이렇게 바꿔줘"
