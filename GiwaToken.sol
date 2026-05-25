// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC20/ERC20.sol";
import "@openzeppelin/contracts/access/Ownable.sol";

/**
 * @title DCACoin
 * @notice GIWA Sepolia 테스트넷에 배포할 나만의 ERC-20 토큰.
 *         DCA 봇(practice.py)이 GIWA(네이티브 토큰)를 보내면 이 토큰을 민팅해 줍니다.
 *
 * ※ 토큰 이름/심볼은 아래 constructor의 ERC20("이름", "심볼") 부분을 바꿔서 설정하세요.
 */
contract DCACoin is ERC20, Ownable {

    // 교환 비율: 1 GIWA = 100 DCA
    uint256 public constant TOKENS_PER_GIWA = 100;

    event TokensPurchased(
        address indexed buyer,
        uint256 giwaAmount,
        uint256 tokenAmount
    );

    /**
     * @dev 배포 시 초기 공급량 없음. buyTokens() 호출 때마다 민팅됩니다.
     *      토큰 이름과 심볼을 원하는 대로 바꾸세요.
     */
    constructor() ERC20("DCA Coin", "DCAC") Ownable(msg.sender) {}

    /**
     * @notice GIWA(네이티브 토큰)를 보내면 DCAC 토큰을 민팅해주는 함수.
     *         DCA 봇이 이 함수를 호출합니다.
     */
    function buyTokens() external payable {
        require(msg.value > 0, "GIWA amount must be greater than 0");

        uint256 tokenAmount = msg.value * TOKENS_PER_GIWA;
        _mint(msg.sender, tokenAmount);

        emit TokensPurchased(msg.sender, msg.value, tokenAmount);
    }

    /**
     * @notice 컨트랙트에 쌓인 GIWA를 owner가 출금합니다.
     */
    function withdrawGIWA() external onlyOwner {
        uint256 balance = address(this).balance;
        require(balance > 0, "No GIWA to withdraw");
        (bool success, ) = payable(owner()).call{value: balance}("");
        require(success, "GIWA withdrawal failed");
    }
}
