// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/// @title OriginAuth — intentionally vulnerable tx.origin demo
/// @notice DO NOT DEPLOY TO MAINNET. The flaw: withdrawAll() checks
/// tx.origin instead of msg.sender. Any contract the owner is tricked
/// into calling can drain the pot to itself, because tx.origin is still
/// the owner while msg.sender is the attacker's contract.
contract OriginAuth {
    address public owner;
    uint256 public pot;

    constructor() {
        owner = msg.sender;
    }

    function fund() external payable {
        pot += msg.value;
    }

    function withdrawAll() external {
        require(tx.origin == owner, "not owner");
        uint256 amount = pot;
        pot = 0;
        payable(msg.sender).transfer(amount);
    }
}
