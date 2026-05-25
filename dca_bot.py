import os
import sys
import requests
from web3 import Web3
from dotenv import load_dotenv

# Windows 터미널 한글/이모지 출력 설정
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

load_dotenv()

# ==========================================
# 1. Web3 및 지갑 설정 (.env 파일에서 로드)
# ==========================================
RPC_URL          = os.getenv("RPC_URL")           # GIWA Sepolia 공개 RPC
WALLET_ADDRESS   = os.getenv("WALLET_ADDRESS")
PRIVATE_KEY      = os.getenv("PRIVATE_KEY")
CONTRACT_ADDRESS = os.getenv("CONTRACT_ADDRESS")  # Remix 배포 후 입력

# 가스비 예비 최소 잔고: 이 금액 이하면 매수 중단 (단위: GIWA)
MIN_RESERVE_GIWA = 0.005

# DCACoin 컨트랙트 ABI (GiwaToken.sol 기준)
CONTRACT_ABI = [
	{
		"inputs": [],
		"stateMutability": "nonpayable",
		"type": "constructor"
	},
	{
		"inputs": [
			{
				"internalType": "address",
				"name": "spender",
				"type": "address"
			},
			{
				"internalType": "uint256",
				"name": "allowance",
				"type": "uint256"
			},
			{
				"internalType": "uint256",
				"name": "needed",
				"type": "uint256"
			}
		],
		"name": "ERC20InsufficientAllowance",
		"type": "error"
	},
	{
		"inputs": [
			{
				"internalType": "address",
				"name": "sender",
				"type": "address"
			},
			{
				"internalType": "uint256",
				"name": "balance",
				"type": "uint256"
			},
			{
				"internalType": "uint256",
				"name": "needed",
				"type": "uint256"
			}
		],
		"name": "ERC20InsufficientBalance",
		"type": "error"
	},
	{
		"inputs": [
			{
				"internalType": "address",
				"name": "approver",
				"type": "address"
			}
		],
		"name": "ERC20InvalidApprover",
		"type": "error"
	},
	{
		"inputs": [
			{
				"internalType": "address",
				"name": "receiver",
				"type": "address"
			}
		],
		"name": "ERC20InvalidReceiver",
		"type": "error"
	},
	{
		"inputs": [
			{
				"internalType": "address",
				"name": "sender",
				"type": "address"
			}
		],
		"name": "ERC20InvalidSender",
		"type": "error"
	},
	{
		"inputs": [
			{
				"internalType": "address",
				"name": "spender",
				"type": "address"
			}
		],
		"name": "ERC20InvalidSpender",
		"type": "error"
	},
	{
		"inputs": [
			{
				"internalType": "address",
				"name": "owner",
				"type": "address"
			}
		],
		"name": "OwnableInvalidOwner",
		"type": "error"
	},
	{
		"inputs": [
			{
				"internalType": "address",
				"name": "account",
				"type": "address"
			}
		],
		"name": "OwnableUnauthorizedAccount",
		"type": "error"
	},
	{
		"anonymous": False,
		"inputs": [
			{
				"indexed": True,
				"internalType": "address",
				"name": "owner",
				"type": "address"
			},
			{
				"indexed": True,
				"internalType": "address",
				"name": "spender",
				"type": "address"
			},
			{
				"indexed": False,
				"internalType": "uint256",
				"name": "value",
				"type": "uint256"
			}
		],
		"name": "Approval",
		"type": "event"
	},
	{
		"anonymous": False,
		"inputs": [
			{
				"indexed": True,
				"internalType": "address",
				"name": "previousOwner",
				"type": "address"
			},
			{
				"indexed": True,
				"internalType": "address",
				"name": "newOwner",
				"type": "address"
			}
		],
		"name": "OwnershipTransferred",
		"type": "event"
	},
	{
		"anonymous": False,
		"inputs": [
			{
				"indexed": True,
				"internalType": "address",
				"name": "buyer",
				"type": "address"
			},
			{
				"indexed": False,
				"internalType": "uint256",
				"name": "giwaAmount",
				"type": "uint256"
			},
			{
				"indexed": False,
				"internalType": "uint256",
				"name": "tokenAmount",
				"type": "uint256"
			}
		],
		"name": "TokensPurchased",
		"type": "event"
	},
	{
		"anonymous": False,
		"inputs": [
			{
				"indexed": True,
				"internalType": "address",
				"name": "from",
				"type": "address"
			},
			{
				"indexed": True,
				"internalType": "address",
				"name": "to",
				"type": "address"
			},
			{
				"indexed": False,
				"internalType": "uint256",
				"name": "value",
				"type": "uint256"
			}
		],
		"name": "Transfer",
		"type": "event"
	},
	{
		"inputs": [],
		"name": "TOKENS_PER_GIWA",
		"outputs": [
			{
				"internalType": "uint256",
				"name": "",
				"type": "uint256"
			}
		],
		"stateMutability": "view",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "address",
				"name": "owner",
				"type": "address"
			},
			{
				"internalType": "address",
				"name": "spender",
				"type": "address"
			}
		],
		"name": "allowance",
		"outputs": [
			{
				"internalType": "uint256",
				"name": "",
				"type": "uint256"
			}
		],
		"stateMutability": "view",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "address",
				"name": "spender",
				"type": "address"
			},
			{
				"internalType": "uint256",
				"name": "value",
				"type": "uint256"
			}
		],
		"name": "approve",
		"outputs": [
			{
				"internalType": "bool",
				"name": "",
				"type": "bool"
			}
		],
		"stateMutability": "nonpayable",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "address",
				"name": "account",
				"type": "address"
			}
		],
		"name": "balanceOf",
		"outputs": [
			{
				"internalType": "uint256",
				"name": "",
				"type": "uint256"
			}
		],
		"stateMutability": "view",
		"type": "function"
	},
	{
		"inputs": [],
		"name": "buyTokens",
		"outputs": [],
		"stateMutability": "payable",
		"type": "function"
	},
	{
		"inputs": [],
		"name": "decimals",
		"outputs": [
			{
				"internalType": "uint8",
				"name": "",
				"type": "uint8"
			}
		],
		"stateMutability": "view",
		"type": "function"
	},
	{
		"inputs": [],
		"name": "name",
		"outputs": [
			{
				"internalType": "string",
				"name": "",
				"type": "string"
			}
		],
		"stateMutability": "view",
		"type": "function"
	},
	{
		"inputs": [],
		"name": "owner",
		"outputs": [
			{
				"internalType": "address",
				"name": "",
				"type": "address"
			}
		],
		"stateMutability": "view",
		"type": "function"
	},
	{
		"inputs": [],
		"name": "renounceOwnership",
		"outputs": [],
		"stateMutability": "nonpayable",
		"type": "function"
	},
	{
		"inputs": [],
		"name": "symbol",
		"outputs": [
			{
				"internalType": "string",
				"name": "",
				"type": "string"
			}
		],
		"stateMutability": "view",
		"type": "function"
	},
	{
		"inputs": [],
		"name": "totalSupply",
		"outputs": [
			{
				"internalType": "uint256",
				"name": "",
				"type": "uint256"
			}
		],
		"stateMutability": "view",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "address",
				"name": "to",
				"type": "address"
			},
			{
				"internalType": "uint256",
				"name": "value",
				"type": "uint256"
			}
		],
		"name": "transfer",
		"outputs": [
			{
				"internalType": "bool",
				"name": "",
				"type": "bool"
			}
		],
		"stateMutability": "nonpayable",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "address",
				"name": "from",
				"type": "address"
			},
			{
				"internalType": "address",
				"name": "to",
				"type": "address"
			},
			{
				"internalType": "uint256",
				"name": "value",
				"type": "uint256"
			}
		],
		"name": "transferFrom",
		"outputs": [
			{
				"internalType": "bool",
				"name": "",
				"type": "bool"
			}
		],
		"stateMutability": "nonpayable",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "address",
				"name": "newOwner",
				"type": "address"
			}
		],
		"name": "transferOwnership",
		"outputs": [],
		"stateMutability": "nonpayable",
		"type": "function"
	},
	{
		"inputs": [],
		"name": "withdrawGIWA",
		"outputs": [],
		"stateMutability": "nonpayable",
		"type": "function"
	}
]

# Web3 연결 초기화
w3 = Web3(Web3.HTTPProvider(RPC_URL))

if not w3.is_connected():
    print("❌ 네트워크 연결 실패! RPC URL을 확인하세요.")
    exit()
else:
    print("✅ GIWA Sepolia 네트워크에 성공적으로 연결되었습니다.")

# ==========================================
# 2. 잔고 확인
# ==========================================
def get_giwa_balance():
    """지갑의 현재 GIWA(네이티브 토큰) 잔고를 반환 (단위: GIWA)"""
    balance_wei = w3.eth.get_balance(WALLET_ADDRESS)
    return float(w3.from_wei(balance_wei, 'ether'))

def print_balance_status(balance):
    """잔고 상태를 시각적으로 출력"""
    if balance >= 0.015:
        status = "🟢 충분"
    elif balance >= 0.008:
        status = "🟡 보통 (파우셋 보충 권장)"
    else:
        status = "🔴 부족 (faucet.lambda256.io/giwa-sepolia 에서 보충)"
    print(f"🏦 현재 GIWA 잔고: {balance:.6f} GIWA  {status}")

# ==========================================
# 3. 투자 알고리즘 (공포/탐욕 지수)
# ==========================================
def get_fear_and_greed_index():
    try:
        response = requests.get("https://api.alternative.me/fng/", timeout=10)
        data = response.json()
        return int(data['data'][0]['value'])
    except Exception as e:
        print(f"지수 데이터를 가져오는 중 오류 발생: {e}")
        return None

def get_investment_weight(index):
    """공포/탐욕 지수에 따른 매수 가중치 반환"""
    if index <= 25: return 2.0   # 극도의 공포: 200%
    elif index <= 45: return 1.5 # 공포: 150%
    elif index <= 55: return 1.0 # 중립: 100%
    elif index <= 75: return 0.5 # 탐욕: 50%
    else: return 0.0             # 극도의 탐욕: 매수 중단

# ==========================================
# 4. Web3 트랜잭션 실행 로직
# ==========================================
def execute_dca_bot(base_giwa_amount):
    print("\n--- 🤖 DCA 봇 실행 (GIWA Sepolia) ---")

    # ── 잔고 확인 ──────────────────────────────
    balance = get_giwa_balance()
    print_balance_status(balance)

    index = get_fear_and_greed_index()
    if index is None:
        return

    weight = get_investment_weight(index)
    invest_amount_giwa = base_giwa_amount * weight

    print(f"📊 현재 공포/탐욕 지수: {index}")
    print(f"⚖️  매수 가중치: {weight * 100:.0f}%")

    if invest_amount_giwa == 0:
        print("🛑 극도의 탐욕 구간: 매수를 일시 중단합니다.")
        return

    # ── 잔고 안전 체크 ─────────────────────────
    # 투자금 + 가스비 예비금(MIN_RESERVE)이 잔고를 초과하면 투자금을 줄임
    max_spendable = balance - MIN_RESERVE_GIWA
    if max_spendable <= 0:
        print(f"⚠️  잔고 부족: 예비금({MIN_RESERVE_GIWA} GIWA) 확보 불가. 매수를 중단합니다.")
        print(f"   👉 파우셋에서 보충: https://faucet.lambda256.io/giwa-sepolia")
        return

    if invest_amount_giwa > max_spendable:
        print(f"⚠️  계획 투자금({invest_amount_giwa:.6f} GIWA)이 가용 잔고 초과.")
        invest_amount_giwa = round(max_spendable, 6)
        print(f"   → 가용 최대 금액({invest_amount_giwa:.6f} GIWA)으로 자동 조정합니다.")

    print(f"💸 최종 투자 수량: {invest_amount_giwa:.6f} GIWA")

    invest_amount_wei = w3.to_wei(invest_amount_giwa, 'ether')

    try:
        contract = w3.eth.contract(address=CONTRACT_ADDRESS, abi=CONTRACT_ABI)
        nonce = w3.eth.get_transaction_count(WALLET_ADDRESS)

        tx = contract.functions.buyTokens().build_transaction({
            'chainId': 91342,
            'gas': 200000,
            'maxFeePerGas': w3.to_wei('10', 'gwei'),
            'maxPriorityFeePerGas': w3.to_wei('2', 'gwei'),
            'nonce': nonce,
            'value': invest_amount_wei
        })

        signed_tx = w3.eth.account.sign_transaction(tx, private_key=PRIVATE_KEY)
        tx_hash = w3.eth.send_raw_transaction(signed_tx.raw_transaction)
        print(f"⏳ 트랜잭션 전송 완료! 대기 중... (Tx Hash: {w3.to_hex(tx_hash)})")

        tx_receipt = w3.eth.wait_for_transaction_receipt(tx_hash)

        if tx_receipt.status == 1:
            print("✅ 토큰 매수 성공!")
            token_balance = contract.functions.balanceOf(WALLET_ADDRESS).call()
            token_readable = token_balance / (10 ** 18)
            remaining = get_giwa_balance()
            print(f"💰 보유 토큰 잔고: {token_readable:.4f} DCAC")
            print(f"🏦 남은 GIWA 잔고: {remaining:.6f} GIWA")
            print(f"🔍 트랜잭션 확인: https://sepolia-explorer.giwa.io/tx/{w3.to_hex(tx_hash)}")
        else:
            print("❌ 트랜잭션이 실패했습니다. (Reverted)")

    except Exception as e:
        print(f"❌ 트랜잭션 실행 중 오류 발생: {e}")

# ==========================================
# 스크립트 실행
# ==========================================
if __name__ == "__main__":
    # 1회 기본 투자금 (단위: GIWA)
    # 0.02 GIWA 보유 기준:
    #   - 중립(100%): 0.001 GIWA/회 → 약 15회 가능 (예비금 0.005 제외)
    #   - 극도공포(200%): 0.002 GIWA/회 → 약 7회 가능
    #   - 파우셋 0.01/일 보충 시 하루 1회 실행이면 장기 지속 가능
    BASE_INVESTMENT_GIWA = 0.001
    execute_dca_bot(BASE_INVESTMENT_GIWA)
