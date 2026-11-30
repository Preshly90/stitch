// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/// @title Vault — intentionally vulnerable reentrancy demo
/// @notice DO NOT DEPLOY TO MAINNET. This contract is deliberately broken
/// for the Stitch security lab. The flaw: withdraw() sends ETH with a
/// low-level call BEFORE zeroing the caller's balance, so a malicious
/// receiver can call withdraw() again and again inside receive().
contract Vault {
    mapping(address => uint256) public balances;

    function deposit() external payable {
        balances[msg.sender] += msg.value;
    }

    function withdraw() external {
        uint256 amount = balances[msg.sender];
        require(amount > 0, "no balance");
        // BUG: external call happens BEFORE the state update below.
        (bool ok, ) = msg.sender.call{value: amount}("");
        require(ok, "call failed");
        balances[msg.sender] = 0;
    }

    function getBalance() external view returns (uint256) {
        return address(this).balance;
    }
}
