// SPDX-License-Identifier: CC0-1.0
pragma solidity ^0.8.24;

/**
 * @title DinkReserveNote ($DINK) — CC0 Nounish Pickleball Currency & Offline Mesh Bearer Settlement
 * @notice Bridges 1:1 reserve-backed ERC-20 court money with physical printed CC0 Noun bills
 *         and offline phone-to-phone mesh-passed ECDSA hash-chain bearer notes.
 *         ⌐◨-◨ Dedicated to the public domain under CC0.
 */
interface IERC20Minimal {
    function transfer(address to, uint256 amount) external returns (bool);
    function transferFrom(address from, address to, uint256 amount) external returns (bool);
}

contract DinkReserveNote {
    string public constant name = "Weave Dink Reserve Note";
    string public constant symbol = "DINK";
    uint8 public constant decimals = 6; // Matches USDC 6-decimal precision (1 DINK = 1_000_000)

    IERC20Minimal public immutable reserveAsset; // e.g., USDC on Base / L2
    address public publicCourtsTreasury;         // Nounish DAO treasury funding public nets & courts
    uint256 public constant MESH_SETTLE_FEE_BPS = 50; // 0.50% fee on final vault redemption -> public courts

    uint256 public totalSupply;
    mapping(address => uint256) public balanceOf;
    mapping(address => mapping(address => uint256)) public allowance;

    /// @notice Tracks active physical or offline-mesh bearer notes by noteId -> current holder pubkey address
    struct BearerNote {
        uint128 denomination; // in 6-decimal DINK units
        uint32 nounHeadId;    // official @nouns/assets CC0 head index (e.g., 152 = head-pickle)
        uint32 nounGlassesId; // official @nouns/assets CC0 noggles index
        uint32 hopCount;      // offline mesh hops recorded on redemption
        address issuer;
        address currentSigner; // ephemeral public key on paper QR or phone Secure Enclave
        bool redeemed;
    }

    /// @notice Single offline mesh hop endorsement: currentSigner signs (noteId, nextSigner, hopIndex)
    struct MeshHop {
        address nextSigner;
        uint32 hopIndex;
        bytes signature;
    }

    mapping(bytes32 => BearerNote) public bearerNotes;

    event Transfer(address indexed from, address indexed to, uint256 amount);
    event Approval(address indexed owner, address indexed spender, uint256 amount);
    event BearerNoteMinted(
        bytes32 indexed noteId,
        address indexed issuer,
        address initialSigner,
        uint128 denomination,
        uint32 nounHeadId,
        uint32 nounGlassesId
    );
    event BearerNoteClaimed(
        bytes32 indexed noteId,
        address indexed redeemer,
        uint128 denomination,
        uint32 totalMeshHops
    );

    constructor(address _reserveAsset, address _publicCourtsTreasury) {
        reserveAsset = IERC20Minimal(_reserveAsset);
        publicCourtsTreasury = _publicCourtsTreasury;
    }

    // -------------------------------------------------------------------------
    // 1:1 Reserve Backing (Deposit USDC -> Mint $DINK, Burn $DINK -> Withdraw)
    // -------------------------------------------------------------------------

    function depositReserve(uint256 amount) external {
        require(reserveAsset.transferFrom(msg.sender, address(this), amount), "RESERVE_TRANSFER_FAILED");
        _mint(msg.sender, amount);
    }

    function redeemReserve(uint256 amount) external {
        _burn(msg.sender, amount);
        uint256 fee = (amount * MESH_SETTLE_FEE_BPS) / 10_000;
        uint256 payout = amount - fee;
        if (fee > 0 && publicCourtsTreasury != address(0)) {
            require(reserveAsset.transfer(publicCourtsTreasury, fee), "FEE_TRANSFER_FAILED");
        }
        require(reserveAsset.transfer(msg.sender, payout), "PAYOUT_FAILED");
    }

    // -------------------------------------------------------------------------
    // Physical Paper Bill & Offline Phone Mesh Bearer Note Engine
    // -------------------------------------------------------------------------

    /**
     * @notice Locks $DINK into a physical printable CC0 Noun banknote or offline-ready phone bearer note.
     * @param noteId Unique serial hash (e.g., keccak256("PB-0100-CC0-0001"))
     * @param initialSigner Ephemeral address corresponding to paper scratch-off QR key or phone enclave key
     * @param denomination Note face value (1, 5, 20, or 100 DINK * 1e6)
     * @param nounHeadId Official @nouns/assets head trait index
     * @param nounGlassesId Official @nouns/assets glasses (Noggles) trait index
     */
    function mintBearerNote(
        bytes32 noteId,
        address initialSigner,
        uint128 denomination,
        uint32 nounHeadId,
        uint32 nounGlassesId
    ) external {
        require(bearerNotes[noteId].issuer == address(0), "NOTE_EXISTS");
        require(initialSigner != address(0) && denomination > 0, "INVALID_NOTE");

        _burn(msg.sender, denomination);

        bearerNotes[noteId] = BearerNote({
            denomination: denomination,
            nounHeadId: nounHeadId,
            nounGlassesId: nounGlassesId,
            hopCount: 0,
            issuer: msg.sender,
            currentSigner: initialSigner,
            redeemed: false
        });

        emit BearerNoteMinted(noteId, msg.sender, initialSigner, denomination, nounHeadId, nounGlassesId);
    }

    /**
     * @notice Settles an offline mesh-passed bearer note (or scanned physical paper bill) back on-chain.
     *         Verifies every offline phone-to-phone signature hop in the endorsement chain, then verifies
     *         the final holder's claim signature authorizing `recipient`.
     */
    function claimMeshBearerNote(
        bytes32 noteId,
        MeshHop[] calldata hops,
        address recipient,
        bytes calldata finalClaimSig
    ) external {
        BearerNote storage note = bearerNotes[noteId];
        require(note.issuer != address(0), "UNKNOWN_NOTE");
        require(!note.redeemed, "ALREADY_REDEEMED");

        address activeSigner = note.currentSigner;
        uint32 expectedHop = note.hopCount + 1;

        for (uint256 i = 0; i < hops.length; i++) {
            require(hops[i].hopIndex == expectedHop, "BAD_HOP_SEQUENCE");
            bytes32 hopDigest = _toEthSignedMessageHash(
                keccak256(abi.encodePacked("WEAVE_DINK_HOP", block.chainid, address(this), noteId, hops[i].nextSigner, expectedHop))
            );
            require(_recover(hopDigest, hops[i].signature) == activeSigner, "INVALID_HOP_SIG");
            activeSigner = hops[i].nextSigner;
            expectedHop++;
        }

        bytes32 claimDigest = _toEthSignedMessageHash(
            keccak256(abi.encodePacked("WEAVE_DINK_CLAIM", block.chainid, address(this), noteId, recipient))
        );
        require(_recover(claimDigest, finalClaimSig) == activeSigner, "INVALID_CLAIM_SIG");

        note.redeemed = true;
        note.currentSigner = address(0);
        note.hopCount = expectedHop - 1;

        _mint(recipient, note.denomination);
        emit BearerNoteClaimed(noteId, recipient, note.denomination, note.hopCount);
    }

    // -------------------------------------------------------------------------
    // Standard ERC-20 Operations
    // -------------------------------------------------------------------------

    function approve(address spender, uint256 amount) external returns (bool) {
        allowance[msg.sender][spender] = amount;
        emit Approval(msg.sender, spender, amount);
        return true;
    }

    function transfer(address to, uint256 amount) external returns (bool) {
        _transfer(msg.sender, to, amount);
        return true;
    }

    function transferFrom(address from, address to, uint256 amount) external returns (bool) {
        uint256 allowed = allowance[from][msg.sender];
        if (allowed != type(uint256).max) {
            require(allowed >= amount, "INSUFFICIENT_ALLOWANCE");
            allowance[from][msg.sender] = allowed - amount;
        }
        _transfer(from, to, amount);
        return true;
    }

    function _transfer(address from, address to, uint256 amount) internal {
        require(balanceOf[from] >= amount, "INSUFFICIENT_BALANCE");
        balanceOf[from] -= amount;
        balanceOf[to] += amount;
        emit Transfer(from, to, amount);
    }

    function _mint(address to, uint256 amount) internal {
        totalSupply += amount;
        balanceOf[to] += amount;
        emit Transfer(address(0), to, amount);
    }

    function _burn(address from, uint256 amount) internal {
        require(balanceOf[from] >= amount, "INSUFFICIENT_BALANCE");
        balanceOf[from] -= amount;
        totalSupply -= amount;
        emit Transfer(from, address(0), amount);
    }

    function _toEthSignedMessageHash(bytes32 hash) internal pure returns (bytes32) {
        return keccak256(abi.encodePacked("\x19Ethereum Signed Message:\n32", hash));
    }

    function _recover(bytes32 digest, bytes calldata sig) internal pure returns (address) {
        require(sig.length == 65, "BAD_SIG_LENGTH");
        bytes32 r;
        bytes32 s;
        uint8 v;
        assembly {
            r := calldataload(sig.offset)
            s := calldataload(add(sig.offset, 32))
            v := byte(0, calldataload(add(sig.offset, 64)))
        }
        if (v < 27) v += 27;
        return ecrecover(digest, v, r, s);
    }
}
