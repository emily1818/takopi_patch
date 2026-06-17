# 🐙 Takopi Patch for Pixel Agents

[Pixel Agents](https://github.com/) 의 기본 캐릭터를 분홍 문어 **타코피**(タコピーの原罪 모티프)로 바꾸는 패치 + 스프라이트 생성기.

![lineup](lineup.png)

5종: `char_0` 기본 · `char_1` 🌹 머리에 꽃 · `char_2` 💗 양 볼 하트 · `char_3` 😢 우는(>3<) · `char_4` ⚡ 번개

모든 캐릭터는 같은 동글동글 몸을 공유하고 표정/장식만 다릅니다. 일할(타이핑) 때 ✨ 반짝입니다.

## 구성
```
scripts/make-takopi.py    # 스프라이트 생성기 (char_0~4 한 번에 생성)
scripts/takopi-base.png   # 베이스 아트(112×96). char_0 = 이 베이스
assets/characters/        # 생성된 char_0.png ~ char_4.png
start-takopi.sh           # standalone 서버 기동 스크립트(포트 3100, 멱등)
takopi-base.patch         # 원본 pixel-agents에 타코피를 적용하는 git 패치
USAGE.md                  # 실행/문제해결/되돌리기 상세 가이드
```

## 빠른 시작
```bash
# 1) 스프라이트 생성 (Pillow 필요)
python3 -m venv .venv && source .venv/bin/activate
pip install pillow
python scripts/make-takopi.py        # webview-ui/public/assets/characters/ 에 char_0~4 생성

# 2) pixel-agents 빌드 후 char_*.png 를 dist/assets/characters/ 와 dist/webview/assets/characters/ 에 복사
# 3) 서버 기동
bash start-takopi.sh                  # http://localhost:3100
```

## 디자인 커스터마이즈
`scripts/make-takopi.py` 상단의 색상 상수와 `face_*` / `acc_*` 함수, `VARIANTS` 테이블만 고치고 다시 실행.
- 베이스는 애니메이션 프레임마다 1~2px 위아래로 까딱거려서, 표정/장식은 프레임별로 눈·머리 위치를 자동 감지(`eye_dy`/`body_dy`)해 정렬합니다.

## 자동 실행 (Claude Code)
`USAGE.md` 참고. 요약: `claude-hook.js` 가 서버가 꺼져 있으면 `start-takopi.sh` 로 자동 기동하도록 패치하면, Claude 켤 때마다 타코피가 자동으로 출근합니다.

---
Made with Claude Code 🤖 · Takopi character © タイザン5/集英社「タコピーの原罪」 (fan pixel art)
