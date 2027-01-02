# 테스터용 웹 (Cloudflare Workers)
로그인한 사람에게만 게임 파일을 보냅니다. 가입에는 관리자가 만든 일회용 코드가 필요합니다.
- 연결: Cloudflare에서 이 저장소를 가져오고 이름 `arclight2`, 루트 디렉터리 `cloud`로 둡니다. DB(`arclight2-db`)는 첫 배포 때 만들어집니다.
- 비밀 값 `OWNER_CODE`(10자 이상)를 Worker 설정에 넣고, 사이트에서 그 코드로 가입하면 관리자 계정이 됩니다. 한 번만 됩니다.
- 코드 관리: `/admin`
- 시험: `npx wrangler dev --port 8799` 뒤 `node ../tests/gate.js http://localhost:8799 <OWNER_CODE>`, `node ../tests/door.js <OWNER_CODE>` (각각 새 DB에서)
- 루트 디렉터리가 `/`이면 저장소 전체가 로그인 없이 그대로 열립니다. 꼭 `cloud`여야 합니다. 배포 뒤 로그아웃 상태에서 첫 주소가 `/login`으로 가는지 확인하세요.
- 배포: `main`에 푸시하면 Cloudflare가 스스로 빌드합니다. GitHub의 Cloudflare 앱(Cloudflare Workers and Pages)이 이 저장소를 볼 수 있어야 합니다. 확인: `/geo/build.txt`가 `main`의 마지막 커밋과 같으면 올라간 것입니다.
