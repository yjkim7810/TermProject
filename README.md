# 🪙 Fear & Greed DCA Bot — GIWA Sepolia

> 공포/탐욕 지수를 기반으로 GIWA Sepolia 테스트넷에서 자동으로 DCA Coin(DCAC)을 매수하는 적립식 투자 봇

---

## 📌 프로젝트 개요

암호화폐 시장의 심리 지표인 **Fear & Greed Index**를 실시간으로 분석하여, 시장이 공포 상태일 때 더 많이 매수하고 탐욕 상태일 때 매수를 줄이거나 중단하는 **자동 DCA(Dollar Cost Averaging) 봇**입니다.

직접 설계한 ERC-20 토큰(DCA Coin)을 Remix에서 GIWA Sepolia 테스트넷에 배포하고, Python 봇과 웹 대시보드를 통해 자동 매수를 실행합니다.

---

## 🏗️ 전체 구조

```
공포/탐욕 지수 API (alternative.me)
        ↓
   알고리즘 (가중치 계산)
        ↓
  buyTokens() 트랜잭션 전송
        ↓
  스마트 컨트랙트 (GIWA Sepolia)
        ↓
  DCA Coin (DCAC) 민팅 → 지갑 수령
```

---

## ⚙️ 매수 알고리즘

| 지수 범위 | 시장 상태 | 매수 가중치 | 투자금 (기본 0.0001 GIWA 기준) |
|:---:|:---:|:---:|:---:|
| 0 ~ 25 | 극도의 공포 😱 | 200% | 0.0002 GIWA |
| 26 ~ 45 | 공포 😨 | 150% | 0.00015 GIWA |
| 46 ~ 55 | 중립 😐 | 100% | 0.0001 GIWA |
| 56 ~ 75 | 탐욕 😏 | 50% | 0.00005 GIWA |
| 76 ~ 100 | 극도의 탐욕 🤑 | 0% (중단) | — |

```
실제 투자금 = 기본 투자금 × 가중치
```

---

## 🛠️ 기술 스택

| 영역 | 기술 |
|---|---|
| 블록체인 네트워크 | GIWA Sepolia Testnet (Chain ID: 91342) |
| 스마트 컨트랙트 | Solidity 0.8.20 + OpenZeppelin ERC-20 |
| 컨트랙트 배포 | Remix IDE + MetaMask |
| 백엔드 봇 | Python 3 (web3.py, requests, python-dotenv) |
| 프론트엔드 | HTML / CSS / JavaScript (ethers.js v5, Chart.js) |
| 외부 API | alternative.me Fear & Greed Index |
| 테스트 토큰 | GIWA Sepolia Faucet (0.01 GIWA/일) |

---

## 📁 파일 구성

```
Blockchain_project/
├── GiwaToken.sol        # ERC-20 스마트 컨트랙트 (DCA Coin)
├── dca_bot.py           # Python 자동매수 봇
├── dca_dashboard.html   # 웹 대시보드 (MetaMask 연동)
├── .env                 # 환경변수 (⚠️ Git 업로드 금지)
├── .gitignore           # .env, .venv 제외 설정
└── README.md
```

---

## 🚀 시작하기

### 1. 사전 준비

- [MetaMask](https://metamask.io/) 설치
- GIWA Sepolia 네트워크 추가

| 항목 | 값 |
|---|---|
| 네트워크 이름 | GIWA Sepolia |
| RPC URL | `https://sepolia-rpc.giwa.io/` |
| Chain ID | `91342` |
| 통화 기호 | ETH |
| 블록 탐색기 | `https://sepolia-explorer.giwa.io` |

- [파우셋](https://faucet.lambda256.io/giwa-sepolia)에서 테스트용 GIWA 수령 (0.01 GIWA/일)

### 2. 패키지 설치

```bash
# 가상환경 생성 (선택)
python -m venv .venv
.venv\Scripts\activate   # Windows

# 의존성 설치
pip install web3 python-dotenv requests
```

### 3. 환경변수 설정

`.env` 파일을 생성하고 아래 내용을 입력합니다.

```env
RPC_URL=https://sepolia-rpc.giwa.io/
WALLET_ADDRESS=0x본인의_지갑_주소
PRIVATE_KEY=본인의_개인키
CONTRACT_ADDRESS=배포한_컨트랙트_주소
```

> ⚠️ **주의**: `.env` 파일은 절대 GitHub에 올리지 마세요. `.gitignore`에 포함되어 있습니다.

### 4. 스마트 컨트랙트 배포 (Remix)

1. [remix.ethereum.org](https://remix.ethereum.org) 접속
2. `GiwaToken.sol` 파일 내용 붙여넣기
3. Compiler: `0.8.20` 선택 후 컴파일
4. Deploy → Environment: **Injected Provider - MetaMask**
5. MetaMask에서 **GIWA Sepolia** 네트워크 선택 후 배포
6. 배포된 컨트랙트 주소를 `.env`의 `CONTRACT_ADDRESS`에 입력

---

### 웹 대시보드 실행

`dca_dashboard.html` 파일을 브라우저에서 열고 MetaMask를 연결합니다.

- **자동 매수**: ▶ 버튼 클릭 → 10초마다 자동으로 트랜잭션 전송
- **수동 매수**: GIWA 수량 입력 후 매수하기 버튼 클릭
- **실시간 확인**: 잔고 차트 및 매수 히스토리 자동 업데이트

---

## 📜 스마트 컨트랙트

**DCA Coin (DCAC)** — ERC-20 토큰

```solidity
// 교환 비율: 1 GIWA = 100 DCAC
uint256 public constant TOKENS_PER_GIWA = 100;

// GIWA를 보내면 DCAC를 민팅
function buyTokens() external payable {
    uint256 tokenAmount = msg.value * TOKENS_PER_GIWA;
    _mint(msg.sender, tokenAmount);
}
```

| 항목 | 내용 |
|---|---|
| 토큰 이름 | DCA Coin |
| 심볼 | DCAC |
| 네트워크 | GIWA Sepolia |
| 교환 비율 | 1 GIWA = 100 DCAC |
| 민팅 방식 | `buyTokens()` 호출 시 즉시 민팅 |

---

## 🔐 보안 주의사항

- `.env` 파일은 **절대 공개 저장소에 업로드하지 마세요**
- 이 프로젝트는 **테스트넷 전용**입니다. 실제 자산에 사용하지 마세요
- 개인키는 테스트 전용 지갑의 것만 사용하세요

---

## 📊 안전장치

- 잔고 부족 시 투자금 **자동 하향 조정**
- 가스비 예비금 **0.005 GIWA 항상 확보**
- 이전 트랜잭션 처리 중 다음 매수 **자동 스킵**
- 극도의 탐욕 구간 자동 **매수 중단**

---

## 📚 참고

- [GIWA Chain 공식 문서](https://docs.giwa.io)
- [GIWA Sepolia 파우셋](https://faucet.lambda256.io/giwa-sepolia)
- [GIWA Sepolia 블록 탐색기](https://sepolia-explorer.giwa.io)
- [Fear & Greed Index API](https://alternative.me/crypto/fear-and-greed-index/)
- [OpenZeppelin ERC-20](https://docs.openzeppelin.com/contracts/4.x/erc20)
