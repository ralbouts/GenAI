import json
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database import get_db
from models.deck import Deck, DeckCard
from models.card import Card

router = APIRouter(prefix="/decks", tags=["decks"])


class DeckCreate(BaseModel):
    name: str
    commander_scryfall_id: str
    partner_scryfall_id: str | None = None
    format: str = "commander"
    bracket: int = 2
    moxfield_url: str | None = None


class DeckUpdate(BaseModel):
    name: str | None = None
    bracket: int | None = None
    moxfield_url: str | None = None


def deck_to_dict(deck: Deck, db: Session) -> dict:
    commander = db.get(Card, deck.commander_scryfall_id)
    partner = db.get(Card, deck.partner_scryfall_id) if deck.partner_scryfall_id else None
    has_proxies = any(c.is_proxy for c in deck.cards)
    return {
        "id": deck.id,
        "name": deck.name,
        "bracket": deck.bracket,
        "format": deck.format,
        "moxfield_url": deck.moxfield_url,
        "has_proxies": has_proxies,
        "card_count": sum(c.quantity for c in deck.cards),
        "commander": {"scryfall_id": commander.scryfall_id, "name": commander.name, "image_uri": commander.image_uri} if commander else None,
        "partner": {"scryfall_id": partner.scryfall_id, "name": partner.name, "image_uri": partner.image_uri} if partner else None,
        "created_at": deck.created_at.isoformat() if deck.created_at else None,
        "updated_at": deck.updated_at.isoformat() if deck.updated_at else None,
    }


@router.get("/")
def list_decks(db: Session = Depends(get_db)):
    decks = db.query(Deck).all()
    return [deck_to_dict(d, db) for d in decks]


@router.get("/{deck_id}")
def get_deck(deck_id: int, db: Session = Depends(get_db)):
    deck = db.get(Deck, deck_id)
    if not deck:
        raise HTTPException(404, "Deck not found")
    return deck_to_dict(deck, db)


@router.get("/{deck_id}/cards")
def get_deck_cards(deck_id: int, db: Session = Depends(get_db)):
    deck = db.get(Deck, deck_id)
    if not deck:
        raise HTTPException(404, "Deck not found")
    result = []
    for dc in deck.cards:
        card = db.get(Card, dc.scryfall_id)
        if card:
            result.append({
                "deck_card_id": dc.id,
                "scryfall_id": dc.scryfall_id,
                "quantity": dc.quantity,
                "is_proxy": dc.is_proxy,
                "category": dc.category,
                "name": card.name,
                "type_line": card.type_line,
                "mana_cost": card.mana_cost,
                "cmc": card.cmc,
                "image_uri": card.image_uri,
                "colors": json.loads(card.colors or "[]"),
            })
    return result


@router.get("/{deck_id}/summary")
def get_deck_summary(deck_id: int, db: Session = Depends(get_db)):
    deck = db.get(Deck, deck_id)
    if not deck:
        raise HTTPException(404, "Deck not found")

    categories = {
        "Card Draw":        lambda t, o: any(x in o for x in ["draw a card", "draw cards", "draw two", "draw three", "draws a card", "draws cards"]),
        "Ramp":             lambda t, o: any(x in o for x in ["search your library for a basic land", "search your library for a land", "add {", "onto the battlefield tapped"]) and "land" in t,
        "Extra Land Drops": lambda t, o: any(x in o for x in ["play an additional land", "play two additional lands", "play a land", "put a land card from your hand onto the battlefield"]),
        "Land Recursion":   lambda t, o: any(x in o for x in ["return target land", "land card from your graveyard", "lands from your graveyard", "play lands from your graveyard"]),
        "Tutors":           lambda t, o: "search your library for a card" in o and "land" not in o,
        "Single Removal":   lambda t, o: any(x in o for x in ["destroy target", "exile target", "return target", "deal 3 damage to target", "deal 4 damage to target"]) and "all" not in o and "each" not in o,
        "Board Wipes":      lambda t, o: any(x in o for x in ["destroy all", "exile all creatures", "deals damage to each creature", "damage to all creatures", "return all"]),
        "Counterspells":    lambda t, o: "counter target" in o,
        "Protection":       lambda t, o: any(x in o for x in ["hexproof", "indestructible", "can't be the target", "shroud"]),
        "Token Generation": lambda t, o: any(x in o for x in ["create a", "create x", "put a", "puts a"] and "token" in o for x in ["create a", "create x", "put a"]),
        "Land-based Damage":lambda t, o: "landfall" in o and "damage" in o,
    }

    result = {}
    for dc in deck.cards:
        if dc.category == "commander":
            continue
        card = db.get(Card, dc.scryfall_id)
        if not card:
            continue
        type_l = (card.type_line or "").lower()
        oracle = (card.oracle_text or "").lower()
        for label, check in categories.items():
            try:
                if check(type_l, oracle):
                    result[label] = result.get(label, 0) + dc.quantity
            except Exception:
                pass

    return dict(sorted(result.items(), key=lambda x: -x[1]))


@router.post("/")
def create_deck(body: DeckCreate, db: Session = Depends(get_db)):
    deck = Deck(**body.model_dump())
    db.add(deck)
    db.commit()
    db.refresh(deck)
    return deck_to_dict(deck, db)


@router.patch("/{deck_id}")
def update_deck(deck_id: int, body: DeckUpdate, db: Session = Depends(get_db)):
    deck = db.get(Deck, deck_id)
    if not deck:
        raise HTTPException(404, "Deck not found")
    for field, value in body.model_dump(exclude_none=True).items():
        setattr(deck, field, value)
    db.commit()
    db.refresh(deck)
    return deck_to_dict(deck, db)


@router.delete("/{deck_id}")
def delete_deck(deck_id: int, db: Session = Depends(get_db)):
    deck = db.get(Deck, deck_id)
    if not deck:
        raise HTTPException(404, "Deck not found")
    db.delete(deck)
    db.commit()
    return {"ok": True}


class DeckCardUpdate(BaseModel):
    is_proxy: bool | None = None
    quantity: int | None = None
    category: str | None = None


@router.patch("/{deck_id}/cards/{deck_card_id}")
def update_deck_card(deck_id: int, deck_card_id: int, body: DeckCardUpdate, db: Session = Depends(get_db)):
    dc = db.get(DeckCard, deck_card_id)
    if not dc or dc.deck_id != deck_id:
        raise HTTPException(404, "Card not found in deck")
    for field, value in body.model_dump(exclude_none=True).items():
        setattr(dc, field, value)
    db.commit()
    return {"ok": True}
