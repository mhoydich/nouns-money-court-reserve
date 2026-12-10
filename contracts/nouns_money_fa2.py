"""
nouns_money_fa2.py - Nouns Money (@nounsmoneyxyz) Multi-Series Collectible & ATM Scrip FA2
SmartPy v0.24.1 · PointCast House Style (contracts/v2) · CC0-1.0

One FA2 contract for the Nouns Money Court, Sanctuary & Local Scrip Archive
(36 CC0 @nouns/assets obverse notes paired with 18 Noggles-free fine-art
intaglio sanctuary reverses).

Key design points (matching PointCast contracts/v2 & tez-experiments):
  1. Single Fungible FA2 contract (`fa2_lib.main`) supplying canonical TZIP-12
     `transfer`, `balance_of`, and `update_operators`, plus TZIP-16/TZIP-21
     per-token metadata (`displayUri` = CC0 Noun obverse, `reverseUri` =
     Noggles-free sanctuary reverse, `artifactUri` = interactive duplex card).
  2. Per-note terms (`price` in mutez, `cap` where 0 = open edition, `is_open`
     boolean): court & hospitality faucet scrips can mint gas-only (`0 mutez`),
     while patron / Golden Slam / bankroll bonds forward 100% of `sp.amount`
     immediately to `self.data.treasury` (Mike's TzSafe / Kukai treasury).
  3. `mint_dedicated(token_id, quantity, recipient_label, venue_tag)`:
     Mints ATM / court notes while recording the human dedication ("For Morgan",
     "140 Main St · Mayberry IPA", "Rec Park Court #2 · 11-9") in the operation
     call parameters & emitted Tezos event — zero unbounded big_map storage
     growth, indexed automatically by TzKT (`v1/operations/transactions`).
  4. Originates `paused = True` so metadata URIs can be verified on Shadownet
     (`rpc.shadownet.teztnets.com`) or Mainnet before administrator unpause.
"""

import json
import os
import smartpy as sp
from smartpy.templates import fa2_lib as fa2

main = fa2.main

HERE = os.path.dirname(os.path.abspath(__file__))
CATALOG_PATH = os.path.join(HERE, "..", "catalog.json")


def load_catalog():
    with open(CATALOG_PATH, "r", encoding="utf-8") as fh:
        return json.load(fh)


def note_token_info(catalog, idx, note):
    base_url = "https://pointcast.xyz/nouns-money/court-reserve"
    front_uri = f"ipfs://PLACEHOLDER_NOUNS_MONEY_FRONT_{note['id'].upper().replace('-', '_')}"
    back_uri = f"ipfs://PLACEHOLDER_NOUNS_MONEY_BACK_{note['reverse'].upper().replace('-', '_')}"
    attributes = json.dumps(
        [
            {"name": "Series", "value": catalog["series"]},
            {"name": "Category", "value": note["category"]},
            {"name": "Art Units", "value": str(note["denom"])},
            {"name": "Serial Prefix", "value": note["serial"]},
            {"name": "CC0 Obverse Trait", "value": note["trait"]},
            {"name": "Noggles-Free Reverse", "value": note["reverse"]},
            {"name": "Orientation", "value": "vertical-9x16" if note.get("vertical") else "horizontal-16x9"},
            {"name": "ATM Cassette Trim", "value": "156 x 66.3 mm"},
            {"name": "License", "value": "CC0-1.0"},
        ],
        ensure_ascii=True,
        separators=(",", ":"),
    )
    return sp.map(
        l={
            "name": sp.scenario_utils.bytes_of_string(f"Nouns Money · {note['title']}"),
            "description": sp.scenario_utils.bytes_of_string(
                f"{note['story']} — {catalog['motto']} ({catalog['finishing_rule']})"
            ),
            "symbol": sp.scenario_utils.bytes_of_string("NMONEY"),
            "decimals": sp.scenario_utils.bytes_of_string("0"),
            "artifactUri": sp.scenario_utils.bytes_of_string(f"{base_url}/n/{note['id']}"),
            "displayUri": sp.scenario_utils.bytes_of_string(front_uri),
            "thumbnailUri": sp.scenario_utils.bytes_of_string(front_uri),
            "reverseUri": sp.scenario_utils.bytes_of_string(back_uri),
            "attributes": sp.scenario_utils.bytes_of_string(attributes),
        }
    )


@sp.module
def m():
    import main

    class NounsMoneyFA2(
        main.Admin,
        main.Fungible,
        main.OnchainviewBalanceOf,
    ):
        def __init__(self, admin_address, treasury_address, contract_metadata, ledger, token_metadata):
            main.OnchainviewBalanceOf.__init__(self)
            main.Fungible.__init__(self, contract_metadata, ledger, token_metadata)
            main.Admin.__init__(self, admin_address)
            self.data.treasury = treasury_address
            self.data.paused = True
            self.data.terms = sp.cast(
                sp.big_map(),
                sp.big_map[
                    sp.nat,
                    sp.record(
                        price=sp.mutez,
                        cap=sp.nat,
                        minted=sp.nat,
                        is_open=sp.bool,
                        slug=sp.string,
                    ),
                ],
            )

        @sp.entrypoint
        def set_paused(self, paused):
            assert sp.sender == self.data.administrator, "FA2_NOT_ADMIN"
            self.data.paused = paused

        @sp.entrypoint
        def set_treasury(self, treasury):
            assert sp.sender == self.data.administrator, "FA2_NOT_ADMIN"
            self.data.treasury = treasury

        @sp.entrypoint
        def configure_note(self, params):
            sp.cast(
                params,
                sp.record(
                    token_id=sp.nat,
                    price=sp.mutez,
                    cap=sp.nat,
                    is_open=sp.bool,
                    slug=sp.string,
                    token_info=sp.map[sp.string, sp.bytes],
                ),
            )
            assert sp.sender == self.data.administrator, "FA2_NOT_ADMIN"
            if params.token_id == self.data.next_token_id:
                self.data.token_metadata[params.token_id] = sp.record(
                    token_id=params.token_id,
                    token_info=params.token_info,
                )
                self.data.terms[params.token_id] = sp.record(
                    price=params.price,
                    cap=params.cap,
                    minted=0,
                    is_open=params.is_open,
                    slug=params.slug,
                )
                self.data.next_token_id += 1
            else:
                assert params.token_id < self.data.next_token_id, "FA2_TOKEN_UNDEFINED"
                prev = self.data.terms[params.token_id]
                self.data.token_metadata[params.token_id] = sp.record(
                    token_id=params.token_id,
                    token_info=params.token_info,
                )
                self.data.terms[params.token_id] = sp.record(
                    price=params.price,
                    cap=params.cap,
                    minted=prev.minted,
                    is_open=params.is_open,
                    slug=params.slug,
                )

        @sp.entrypoint
        def mint_dedicated(self, params):
            """
            Dispense / mint one or more Nouns Money notes via Kukai / Beacon.
            `recipient_label` ("For Morgan", "Court #2 Winner") and `venue_tag`
            ("ATM-ONLINE", "ESBC-140-MAIN") live in call params & emitted event
            so TzKT indexes provenance with O(1) contract storage.
            """
            sp.cast(
                params,
                sp.record(
                    to_=sp.address,
                    token_id=sp.nat,
                    quantity=sp.nat,
                    recipient_label=sp.string,
                    venue_tag=sp.string,
                ),
            )
            assert not self.data.paused, "NOUNS_MONEY_PAUSED"
            assert params.quantity > 0 and params.quantity <= 25, "INVALID_QTY"
            assert len(params.recipient_label) <= 120, "LABEL_TOO_LONG"
            assert len(params.venue_tag) <= 64, "VENUE_TOO_LONG"
            assert params.token_id in self.data.terms, "FA2_TOKEN_UNDEFINED"

            term = self.data.terms[params.token_id]
            assert term.is_open, "NOTE_EDITION_CLOSED"
            if term.cap > 0:
                assert term.minted + params.quantity <= term.cap, "EDITION_CAP_REACHED"

            expected_total = sp.split_tokens(term.price, params.quantity, 1)
            assert sp.amount == expected_total, "WRONG_TEZ_AMOUNT"

            ledger_key = (params.to_, params.token_id)
            current_bal = self.data.ledger.get(ledger_key, default=0)
            self.data.ledger[ledger_key] = current_bal + params.quantity

            self.data.terms[params.token_id] = sp.record(
                price=term.price,
                cap=term.cap,
                minted=term.minted + params.quantity,
                is_open=term.is_open,
                slug=term.slug,
            )

            if sp.amount > sp.mutez(0):
                sp.send(self.data.treasury, sp.amount)

            sp.emit(
                sp.record(
                    minter=sp.sender,
                    to_=params.to_,
                    token_id=params.token_id,
                    quantity=params.quantity,
                    slug=term.slug,
                    recipient_label=params.recipient_label,
                    venue_tag=params.venue_tag,
                ),
                tag="nouns_money_dispense",
            )


# =============================================================================
# SMARTPY v0.24.1 UNIT TESTS & MICHELSON COMPILATION ARTIFACTS
# =============================================================================
@sp.add_test()
def test_and_compile_nouns_money_fa2():
    scenario = sp.test_scenario("nouns_money_build", [fa2.t, fa2.main, m])
    admin = sp.address("tz2FjJhB1gb9Xc2qNB7QgFkdBZkGCCRMxdFw")
    alice = sp.test_account("Alice")
    bob = sp.test_account("Bob")

    contract_meta = sp.scenario_utils.metadata_of_url(
        "https://nouns-money-court-reserve.mhoydich.workers.dev/api/tezos-metadata/contract.json"
    )
    c = m.NounsMoneyFA2(
        admin_address=admin,
        treasury_address=admin,
        contract_metadata=contract_meta,
        ledger={},
        token_metadata=[],
    )
    scenario += c
    scenario.verify(c.data.paused)

    # Configure token #0 (For Morgan, 0 mutez gas-only, cap 200) & token #1 (Golden Slam, 2 tez, cap 500)
    c.configure_note(
        token_id=0,
        price=sp.mutez(0),
        cap=200,
        is_open=True,
        slug="for-morgan",
        token_info=sp.map(
            l={
                "": sp.scenario_utils.bytes_of_string(
                    "https://nouns-money-court-reserve.mhoydich.workers.dev/api/tezos-metadata/0.json"
                )
            }
        ),
        _sender=admin,
    )
    c.configure_note(
        token_id=1,
        price=sp.mutez(2_000_000),
        cap=2,
        is_open=True,
        slug="slam-500",
        token_info=sp.map(
            l={
                "": sp.scenario_utils.bytes_of_string(
                    "https://nouns-money-court-reserve.mhoydich.workers.dev/api/tezos-metadata/1.json"
                )
            }
        ),
        _sender=admin,
    )

    # Reject mint while paused
    c.mint_dedicated(
        to_=alice.address, token_id=0, quantity=1,
        recipient_label="For Morgan", venue_tag="El Segundo",
        _sender=alice, _valid=False, _exception="NOUNS_MONEY_PAUSED",
    )

    # Unpause & mint free court/dedication scrip + paid bond forwarding 100% to treasury
    c.set_paused(False, _sender=admin)
    c.mint_dedicated(
        to_=alice.address, token_id=0, quantity=2,
        recipient_label="For Morgan - 20+ Years", venue_tag="ATM-MAIN-ST",
        _sender=alice,
    )
    scenario.verify(c.data.ledger[(alice.address, 0)] == 2)

    c.mint_dedicated(
        to_=bob.address, token_id=1, quantity=2,
        recipient_label="Court #1 Champions", venue_tag="SMASH-815-NASH",
        _sender=bob, _amount=sp.mutez(4_000_000),
    )
    scenario.verify(c.data.ledger[(bob.address, 1)] == 2)
    scenario.verify(c.balance == sp.mutez(0))

    # Enforce cap
    c.mint_dedicated(
        to_=alice.address, token_id=1, quantity=1,
        recipient_label="Overflow", venue_tag="TEST",
        _sender=alice, _amount=sp.mutez(2_000_000),
        _valid=False, _exception="EDITION_CAP_REACHED",
    )

    # Standard FA2 TZIP-12 transfer works
    c.transfer(
        [sp.record(from_=alice.address, txs=[sp.record(to_=bob.address, token_id=0, amount=1)])],
        _sender=alice,
    )
    scenario.verify(c.data.ledger[(bob.address, 0)] == 1)
