// SPDX-License-Identifier: CC0-1.0
pragma solidity ^0.8.24;

/**
 * @title CourtWagerEscrow — Real-Money Pickleball Court Pot, Skins & Erne/ATP Bounty Escrow
 * @notice Locks $DINK stakes for singles/doubles court games (0-0-2 to 11, Skins, King of the Court)
 *         and settles instantaneously upon mutual 2-captain court sign-off.
 */
interface IDinkToken {
    function transfer(address to, uint256 amount) external returns (bool);
    function transferFrom(address from, address to, uint256 amount) external returns (bool);
}

contract CourtWagerEscrow {
    IDinkToken public immutable dink;

    enum MatchState { Open, Locked, Settled, Refunded }

    struct CourtPot {
        address teamACaptain;
        address teamAPartner;
        address teamBCaptain;
        address teamBPartner;
        uint128 stakePerTeam;
        uint128 atpErneBountyPool;
        uint64 createdAt;
        MatchState state;
    }

    uint256 public nextMatchId = 1;
    mapping(uint256 => CourtPot) public matches;

    event CourtPotCreated(uint256 indexed matchId, address indexed teamACaptain, uint128 stakePerTeam, uint128 bountyPool);
    event CourtPotLocked(uint256 indexed matchId, address indexed teamBCaptain, uint256 totalPot);
    event CourtPotSettled(uint256 indexed matchId, uint8 winningTeam, address bountyWinner, uint8 scoreA, uint8 scoreB);

    constructor(address _dink) {
        dink = IDinkToken(_dink);
    }

    function createCourtPot(
        address partnerA,
        uint128 stakePerTeam,
        uint128 bountyContribution
    ) external returns (uint256 matchId) {
        require(stakePerTeam > 0, "ZERO_STAKE");
        uint256 deposit = uint256(stakePerTeam) + uint256(bountyContribution);
        require(dink.transferFrom(msg.sender, address(this), deposit), "STAKE_FAILED");

        matchId = nextMatchId++;
        matches[matchId] = CourtPot({
            teamACaptain: msg.sender,
            teamAPartner: partnerA == address(0) ? msg.sender : partnerA,
            teamBCaptain: address(0),
            teamBPartner: address(0),
            stakePerTeam: stakePerTeam,
            atpErneBountyPool: bountyContribution,
            createdAt: uint64(block.timestamp),
            state: MatchState.Open
        });

        emit CourtPotCreated(matchId, msg.sender, stakePerTeam, bountyContribution);
    }

    function joinCourtPot(uint256 matchId, address partnerB, uint128 bountyContribution) external {
        CourtPot storage m = matches[matchId];
        require(m.state == MatchState.Open, "NOT_OPEN");
        uint256 deposit = uint256(m.stakePerTeam) + uint256(bountyContribution);
        require(dink.transferFrom(msg.sender, address(this), deposit), "JOIN_STAKE_FAILED");

        m.teamBCaptain = msg.sender;
        m.teamBPartner = partnerB == address(0) ? msg.sender : partnerB;
        m.atpErneBountyPool += bountyContribution;
        m.state = MatchState.Locked;

        emit CourtPotLocked(matchId, msg.sender, uint256(m.stakePerTeam) * 2 + m.atpErneBountyPool);
    }

    /**
     * @notice Settles a locked match immediately when the losing captain calls or counter-signs result.
     * @param winningTeam 1 for Team A, 2 for Team B
     * @param bountyWinner Player who landed an Around-The-Post (ATP) or Erne shot (or address(0) to split with winners)
     */
    function concedeOrSettle(
        uint256 matchId,
        uint8 winningTeam,
        address bountyWinner,
        uint8 scoreA,
        uint8 scoreB
    ) external {
        CourtPot storage m = matches[matchId];
        require(m.state == MatchState.Locked, "NOT_LOCKED");
        require(winningTeam == 1 || winningTeam == 2, "BAD_TEAM");

        // Instant trustless court concession: losing captain taps "Concede & Release Pot"
        if (winningTeam == 1) {
            require(msg.sender == m.teamBCaptain, "ONLY_TEAM_B_CAN_CONCEDE_TO_A");
        } else {
            require(msg.sender == m.teamACaptain, "ONLY_TEAM_A_CAN_CONCEDE_TO_B");
        }

        m.state = MatchState.Settled;

        uint256 mainPot = uint256(m.stakePerTeam) * 2;
        uint256 bounty = m.atpErneBountyPool;
        if (bountyWinner == address(0)) {
            mainPot += bounty;
            bounty = 0;
        }

        (address cap, address part) = winningTeam == 1
            ? (m.teamACaptain, m.teamAPartner)
            : (m.teamBCaptain, m.teamBPartner);

        uint256 half = mainPot / 2;
        require(dink.transfer(cap, mainPot - half), "CAPTAIN_PAYOUT_FAILED");
        require(dink.transfer(part, half), "PARTNER_PAYOUT_FAILED");

        if (bounty > 0) {
            require(dink.transfer(bountyWinner, bounty), "BOUNTY_PAYOUT_FAILED");
        }

        emit CourtPotSettled(matchId, winningTeam, bountyWinner, scoreA, scoreB);
    }
}
