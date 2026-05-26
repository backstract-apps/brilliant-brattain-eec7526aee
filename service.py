from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_hero_abilities(
    request: Request,
    db: Session,
):

    query = db.query(models.HeroAbilities)

    hero_abilities_all = query.all()
    hero_abilities_all = (
        [new_data.to_dict() for new_data in hero_abilities_all]
        if hero_abilities_all
        else hero_abilities_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hero_abilities_all": hero_abilities_all},
    }
    return res


async def get_clubs(
    request: Request,
    db: Session,
):

    query = db.query(models.Clubs)

    clubs_all = query.all()
    clubs_all = (
        [new_data.to_dict() for new_data in clubs_all] if clubs_all else clubs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"clubs_all": clubs_all},
    }
    return res


async def get_hero_skins(
    request: Request,
    db: Session,
):

    query = db.query(models.HeroSkins)

    hero_skins_all = query.all()
    hero_skins_all = (
        [new_data.to_dict() for new_data in hero_skins_all]
        if hero_skins_all
        else hero_skins_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hero_skins_all": hero_skins_all},
    }
    return res


async def get_heroes(
    request: Request,
    db: Session,
):

    query = db.query(models.Heroes)

    heroes_all = query.all()
    heroes_all = (
        [new_data.to_dict() for new_data in heroes_all] if heroes_all else heroes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"heroes_all": heroes_all},
    }
    return res


async def get_arena_spawn_points(
    request: Request,
    db: Session,
):

    query = db.query(models.ArenaSpawnPoints)

    arena_spawn_points_all = query.all()
    arena_spawn_points_all = (
        [new_data.to_dict() for new_data in arena_spawn_points_all]
        if arena_spawn_points_all
        else arena_spawn_points_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"arena_spawn_points_all": arena_spawn_points_all},
    }
    return res


async def get_match_participants(
    request: Request,
    db: Session,
):

    query = db.query(models.MatchParticipants)

    match_participants_all = query.all()
    match_participants_all = (
        [new_data.to_dict() for new_data in match_participants_all]
        if match_participants_all
        else match_participants_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"match_participants_all": match_participants_all},
    }
    return res


async def put_player_friends_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlayerFriendsId,
):
    id: str = raw_data.id
    player_id: Union[int, float] = raw_data.player_id
    friend_player_id: Union[int, float] = raw_data.friend_player_id
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.PlayerFriends)
    query = query.filter(and_(models.PlayerFriends.id == id))
    player_friends_edited_record = query.first()

    if player_friends_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "player_id": player_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "friend_player_id": friend_player_id,
        }.items():
            setattr(player_friends_edited_record, key, value)

        db.commit()

        db.refresh(player_friends_edited_record)

        player_friends_edited_record = (
            player_friends_edited_record.to_dict()
            if hasattr(player_friends_edited_record, "to_dict")
            else vars(player_friends_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_friends_edited_record": player_friends_edited_record},
    }
    return res


async def get_battle_pass_tiers(
    request: Request,
    db: Session,
):

    query = db.query(models.BattlePassTiers)

    battle_pass_tiers_all = query.all()
    battle_pass_tiers_all = (
        [new_data.to_dict() for new_data in battle_pass_tiers_all]
        if battle_pass_tiers_all
        else battle_pass_tiers_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"battle_pass_tiers_all": battle_pass_tiers_all},
    }
    return res


async def get_player_battle_pass(
    request: Request,
    db: Session,
):

    query = db.query(models.PlayerBattlePass)

    player_battle_pass_all = query.all()
    player_battle_pass_all = (
        [new_data.to_dict() for new_data in player_battle_pass_all]
        if player_battle_pass_all
        else player_battle_pass_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_battle_pass_all": player_battle_pass_all},
    }
    return res


async def get_season_rewards(
    request: Request,
    db: Session,
):

    query = db.query(models.SeasonRewards)

    season_rewards_all = query.all()
    season_rewards_all = (
        [new_data.to_dict() for new_data in season_rewards_all]
        if season_rewards_all
        else season_rewards_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"season_rewards_all": season_rewards_all},
    }
    return res


async def post_game_modes(
    request: Request,
    db: Session,
    raw_data: schemas.PostGameModes,
):
    name: str = raw_data.name
    description: str = raw_data.description
    max_players: Union[int, float] = raw_data.max_players
    win_condition: str = raw_data.win_condition
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "is_active": is_active,
        "description": description,
        "max_players": max_players,
        "created_at_dt": created_at_dt,
        "win_condition": win_condition,
    }
    new_game_modes = models.GameModes(**record_to_be_added)
    db.add(new_game_modes)
    db.commit()
    db.refresh(new_game_modes)
    game_modes_inserted_record = new_game_modes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_modes_inserted_record": game_modes_inserted_record},
    }
    return res


async def get_matches(
    request: Request,
    db: Session,
):

    query = db.query(models.Matches)

    matches_all = query.all()
    matches_all = (
        [new_data.to_dict() for new_data in matches_all] if matches_all else matches_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"matches_all": matches_all},
    }
    return res


async def get_leaderboard_seasons(
    request: Request,
    db: Session,
):

    query = db.query(models.LeaderboardSeasons)

    leaderboard_seasons_all = query.all()
    leaderboard_seasons_all = (
        [new_data.to_dict() for new_data in leaderboard_seasons_all]
        if leaderboard_seasons_all
        else leaderboard_seasons_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leaderboard_seasons_all": leaderboard_seasons_all},
    }
    return res


async def get_arenas(
    request: Request,
    db: Session,
):

    query = db.query(models.Arenas)

    arenas_all = query.all()
    arenas_all = (
        [new_data.to_dict() for new_data in arenas_all] if arenas_all else arenas_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"arenas_all": arenas_all},
    }
    return res


async def get_player_purchases(
    request: Request,
    db: Session,
):

    query = db.query(models.PlayerPurchases)

    player_purchases_all = query.all()
    player_purchases_all = (
        [new_data.to_dict() for new_data in player_purchases_all]
        if player_purchases_all
        else player_purchases_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_purchases_all": player_purchases_all},
    }
    return res


async def get_battle_pass_seasons(
    request: Request,
    db: Session,
):

    query = db.query(models.BattlePassSeasons)

    battle_pass_seasons_all = query.all()
    battle_pass_seasons_all = (
        [new_data.to_dict() for new_data in battle_pass_seasons_all]
        if battle_pass_seasons_all
        else battle_pass_seasons_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"battle_pass_seasons_all": battle_pass_seasons_all},
    }
    return res


async def get_club_messages(
    request: Request,
    db: Session,
):

    query = db.query(models.ClubMessages)

    club_messages_all = query.all()
    club_messages_all = (
        [new_data.to_dict() for new_data in club_messages_all]
        if club_messages_all
        else club_messages_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"club_messages_all": club_messages_all},
    }
    return res


async def get_game_modes(
    request: Request,
    db: Session,
):

    query = db.query(models.GameModes)

    game_modes_all = query.all()
    game_modes_all = (
        [new_data.to_dict() for new_data in game_modes_all]
        if game_modes_all
        else game_modes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_modes_all": game_modes_all},
    }
    return res


async def get_game_modes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GameModes)
    query = query.filter(and_(models.GameModes.id == id))

    game_modes_one = query.first()

    game_modes_one = (
        (
            game_modes_one.to_dict()
            if hasattr(game_modes_one, "to_dict")
            else vars(game_modes_one)
        )
        if game_modes_one
        else game_modes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_modes_one": game_modes_one},
    }
    return res


async def get_player_chest_openings(
    request: Request,
    db: Session,
):

    query = db.query(models.PlayerChestOpenings)

    player_chest_openings_all = query.all()
    player_chest_openings_all = (
        [new_data.to_dict() for new_data in player_chest_openings_all]
        if player_chest_openings_all
        else player_chest_openings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_chest_openings_all": player_chest_openings_all},
    }
    return res


async def get_player_chest_openings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerChestOpenings)
    query = query.filter(and_(models.PlayerChestOpenings.id == id))

    player_chest_openings_one = query.first()

    player_chest_openings_one = (
        (
            player_chest_openings_one.to_dict()
            if hasattr(player_chest_openings_one, "to_dict")
            else vars(player_chest_openings_one)
        )
        if player_chest_openings_one
        else player_chest_openings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_chest_openings_one": player_chest_openings_one},
    }
    return res


async def post_player_chest_openings(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlayerChestOpenings,
):
    player_id: Union[int, float] = raw_data.player_id
    chest_id: Union[int, float] = raw_data.chest_id
    coins_received: Union[int, float] = raw_data.coins_received
    power_points_received: Union[int, float] = raw_data.power_points_received
    hero_received_id: Union[int, float] = raw_data.hero_received_id
    skin_received_id: Union[int, float] = raw_data.skin_received_id
    opened_at_dt: str = convert_to_datetime(raw_data.opened_at_dt)

    record_to_be_added = {
        "chest_id": chest_id,
        "player_id": player_id,
        "opened_at_dt": opened_at_dt,
        "coins_received": coins_received,
        "hero_received_id": hero_received_id,
        "skin_received_id": skin_received_id,
        "power_points_received": power_points_received,
    }
    new_player_chest_openings = models.PlayerChestOpenings(**record_to_be_added)
    db.add(new_player_chest_openings)
    db.commit()
    db.refresh(new_player_chest_openings)
    player_chest_openings_inserted_record = new_player_chest_openings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "player_chest_openings_inserted_record": player_chest_openings_inserted_record
        },
    }
    return res


async def get_club_members(
    request: Request,
    db: Session,
):

    query = db.query(models.ClubMembers)

    club_members_all = query.all()
    club_members_all = (
        [new_data.to_dict() for new_data in club_members_all]
        if club_members_all
        else club_members_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"club_members_all": club_members_all},
    }
    return res


async def get_shop_items(
    request: Request,
    db: Session,
):

    query = db.query(models.ShopItems)

    shop_items_all = query.all()
    shop_items_all = (
        [new_data.to_dict() for new_data in shop_items_all]
        if shop_items_all
        else shop_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_items_all": shop_items_all},
    }
    return res


async def get_shop_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ShopItems)
    query = query.filter(and_(models.ShopItems.id == id))

    shop_items_one = query.first()

    shop_items_one = (
        (
            shop_items_one.to_dict()
            if hasattr(shop_items_one, "to_dict")
            else vars(shop_items_one)
        )
        if shop_items_one
        else shop_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_items_one": shop_items_one},
    }
    return res


async def post_shop_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostShopItems,
):
    name: str = raw_data.name
    item_type: str = raw_data.item_type
    gem_price: Union[int, float] = raw_data.gem_price
    real_money_price: float = raw_data.real_money_price
    hero_id: Union[int, float] = raw_data.hero_id
    skin_id: Union[int, float] = raw_data.skin_id
    gems_granted: Union[int, float] = raw_data.gems_granted
    coins_granted: Union[int, float] = raw_data.coins_granted
    is_daily_deal: Union[int, float] = raw_data.is_daily_deal
    is_active: Union[int, float] = raw_data.is_active
    available_from_dt: str = convert_to_datetime(raw_data.available_from_dt)
    available_until_dt: str = convert_to_datetime(raw_data.available_until_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "hero_id": hero_id,
        "skin_id": skin_id,
        "gem_price": gem_price,
        "is_active": is_active,
        "item_type": item_type,
        "gems_granted": gems_granted,
        "coins_granted": coins_granted,
        "created_at_dt": created_at_dt,
        "is_daily_deal": is_daily_deal,
        "real_money_price": real_money_price,
        "available_from_dt": available_from_dt,
        "available_until_dt": available_until_dt,
    }
    new_shop_items = models.ShopItems(**record_to_be_added)
    db.add(new_shop_items)
    db.commit()
    db.refresh(new_shop_items)
    shop_items_inserted_record = new_shop_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_items_inserted_record": shop_items_inserted_record},
    }
    return res


async def get_player_purchases_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerPurchases)
    query = query.filter(and_(models.PlayerPurchases.id == id))

    player_purchases_one = query.first()

    player_purchases_one = (
        (
            player_purchases_one.to_dict()
            if hasattr(player_purchases_one, "to_dict")
            else vars(player_purchases_one)
        )
        if player_purchases_one
        else player_purchases_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_purchases_one": player_purchases_one},
    }
    return res


async def get_chests(
    request: Request,
    db: Session,
):

    query = db.query(models.Chests)

    chests_all = query.all()
    chests_all = (
        [new_data.to_dict() for new_data in chests_all] if chests_all else chests_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chests_all": chests_all},
    }
    return res


async def get_chests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Chests)
    query = query.filter(and_(models.Chests.id == id))

    chests_one = query.first()

    chests_one = (
        (chests_one.to_dict() if hasattr(chests_one, "to_dict") else vars(chests_one))
        if chests_one
        else chests_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chests_one": chests_one},
    }
    return res


async def post_chests(
    request: Request,
    db: Session,
    raw_data: schemas.PostChests,
):
    name: str = raw_data.name
    chest_type: str = raw_data.chest_type
    gem_cost: Union[int, float] = raw_data.gem_cost
    coin_cost: Union[int, float] = raw_data.coin_cost
    power_points_min: Union[int, float] = raw_data.power_points_min
    power_points_max: Union[int, float] = raw_data.power_points_max
    coins_min: Union[int, float] = raw_data.coins_min
    coins_max: Union[int, float] = raw_data.coins_max
    hero_drop_chance: float = raw_data.hero_drop_chance
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "gem_cost": gem_cost,
        "coin_cost": coin_cost,
        "coins_max": coins_max,
        "coins_min": coins_min,
        "chest_type": chest_type,
        "created_at_dt": created_at_dt,
        "hero_drop_chance": hero_drop_chance,
        "power_points_max": power_points_max,
        "power_points_min": power_points_min,
    }
    new_chests = models.Chests(**record_to_be_added)
    db.add(new_chests)
    db.commit()
    db.refresh(new_chests)
    chests_inserted_record = new_chests.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chests_inserted_record": chests_inserted_record},
    }
    return res


async def get_leaderboard_seasons_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeaderboardSeasons)
    query = query.filter(and_(models.LeaderboardSeasons.id == id))

    leaderboard_seasons_one = query.first()

    leaderboard_seasons_one = (
        (
            leaderboard_seasons_one.to_dict()
            if hasattr(leaderboard_seasons_one, "to_dict")
            else vars(leaderboard_seasons_one)
        )
        if leaderboard_seasons_one
        else leaderboard_seasons_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leaderboard_seasons_one": leaderboard_seasons_one},
    }
    return res


async def post_leaderboard_seasons(
    request: Request,
    db: Session,
    raw_data: schemas.PostLeaderboardSeasons,
):
    name: str = raw_data.name
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    ended_at_dt: str = convert_to_datetime(raw_data.ended_at_dt)
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "is_active": is_active,
        "ended_at_dt": ended_at_dt,
        "created_at_dt": created_at_dt,
        "started_at_dt": started_at_dt,
    }
    new_leaderboard_seasons = models.LeaderboardSeasons(**record_to_be_added)
    db.add(new_leaderboard_seasons)
    db.commit()
    db.refresh(new_leaderboard_seasons)
    leaderboard_seasons_inserted_record = new_leaderboard_seasons.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "leaderboard_seasons_inserted_record": leaderboard_seasons_inserted_record
        },
    }
    return res


async def put_leaderboard_seasons_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLeaderboardSeasonsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    ended_at_dt: str = convert_to_datetime(raw_data.ended_at_dt)
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.LeaderboardSeasons)
    query = query.filter(and_(models.LeaderboardSeasons.id == id))
    leaderboard_seasons_edited_record = query.first()

    if leaderboard_seasons_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "is_active": is_active,
            "ended_at_dt": ended_at_dt,
            "created_at_dt": created_at_dt,
            "started_at_dt": started_at_dt,
        }.items():
            setattr(leaderboard_seasons_edited_record, key, value)

        db.commit()

        db.refresh(leaderboard_seasons_edited_record)

        leaderboard_seasons_edited_record = (
            leaderboard_seasons_edited_record.to_dict()
            if hasattr(leaderboard_seasons_edited_record, "to_dict")
            else vars(leaderboard_seasons_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "leaderboard_seasons_edited_record": leaderboard_seasons_edited_record
        },
    }
    return res


async def delete_leaderboard_seasons_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeaderboardSeasons)
    query = query.filter(and_(models.LeaderboardSeasons.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        leaderboard_seasons_deleted = record_to_delete.to_dict()
    else:
        leaderboard_seasons_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leaderboard_seasons_deleted": leaderboard_seasons_deleted},
    }
    return res


async def get_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.Notifications)

    notifications_all = query.all()
    notifications_all = (
        [new_data.to_dict() for new_data in notifications_all]
        if notifications_all
        else notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_all": notifications_all},
    }
    return res


async def put_game_modes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGameModesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    description: str = raw_data.description
    max_players: Union[int, float] = raw_data.max_players
    win_condition: str = raw_data.win_condition
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.GameModes)
    query = query.filter(and_(models.GameModes.id == id))
    game_modes_edited_record = query.first()

    if game_modes_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "is_active": is_active,
            "description": description,
            "max_players": max_players,
            "created_at_dt": created_at_dt,
            "win_condition": win_condition,
        }.items():
            setattr(game_modes_edited_record, key, value)

        db.commit()

        db.refresh(game_modes_edited_record)

        game_modes_edited_record = (
            game_modes_edited_record.to_dict()
            if hasattr(game_modes_edited_record, "to_dict")
            else vars(game_modes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_modes_edited_record": game_modes_edited_record},
    }
    return res


async def delete_game_modes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GameModes)
    query = query.filter(and_(models.GameModes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        game_modes_deleted = record_to_delete.to_dict()
    else:
        game_modes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_modes_deleted": game_modes_deleted},
    }
    return res


async def get_player_friends(
    request: Request,
    db: Session,
):

    query = db.query(models.PlayerFriends)

    player_friends_all = query.all()
    player_friends_all = (
        [new_data.to_dict() for new_data in player_friends_all]
        if player_friends_all
        else player_friends_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_friends_all": player_friends_all},
    }
    return res


async def get_player_friends_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerFriends)
    query = query.filter(and_(models.PlayerFriends.id == id))

    player_friends_one = query.first()

    player_friends_one = (
        (
            player_friends_one.to_dict()
            if hasattr(player_friends_one, "to_dict")
            else vars(player_friends_one)
        )
        if player_friends_one
        else player_friends_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_friends_one": player_friends_one},
    }
    return res


async def post_player_friends(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlayerFriends,
):
    player_id: Union[int, float] = raw_data.player_id
    friend_player_id: Union[int, float] = raw_data.friend_player_id
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "player_id": player_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "friend_player_id": friend_player_id,
    }
    new_player_friends = models.PlayerFriends(**record_to_be_added)
    db.add(new_player_friends)
    db.commit()
    db.refresh(new_player_friends)
    player_friends_inserted_record = new_player_friends.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_friends_inserted_record": player_friends_inserted_record},
    }
    return res


async def get_club_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ClubMessages)
    query = query.filter(and_(models.ClubMessages.id == id))

    club_messages_one = query.first()

    club_messages_one = (
        (
            club_messages_one.to_dict()
            if hasattr(club_messages_one, "to_dict")
            else vars(club_messages_one)
        )
        if club_messages_one
        else club_messages_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"club_messages_one": club_messages_one},
    }
    return res


async def post_club_messages(
    request: Request,
    db: Session,
    raw_data: schemas.PostClubMessages,
):
    club_id: Union[int, float] = raw_data.club_id
    player_id: Union[int, float] = raw_data.player_id
    message: str = raw_data.message
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)

    record_to_be_added = {
        "club_id": club_id,
        "message": message,
        "player_id": player_id,
        "sent_at_dt": sent_at_dt,
    }
    new_club_messages = models.ClubMessages(**record_to_be_added)
    db.add(new_club_messages)
    db.commit()
    db.refresh(new_club_messages)
    club_messages_inserted_record = new_club_messages.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"club_messages_inserted_record": club_messages_inserted_record},
    }
    return res


async def put_club_messages_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutClubMessagesId,
):
    id: str = raw_data.id
    club_id: Union[int, float] = raw_data.club_id
    player_id: Union[int, float] = raw_data.player_id
    message: str = raw_data.message
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)

    query = db.query(models.ClubMessages)
    query = query.filter(and_(models.ClubMessages.id == id))
    club_messages_edited_record = query.first()

    if club_messages_edited_record:
        for key, value in {
            "id": id,
            "club_id": club_id,
            "message": message,
            "player_id": player_id,
            "sent_at_dt": sent_at_dt,
        }.items():
            setattr(club_messages_edited_record, key, value)

        db.commit()

        db.refresh(club_messages_edited_record)

        club_messages_edited_record = (
            club_messages_edited_record.to_dict()
            if hasattr(club_messages_edited_record, "to_dict")
            else vars(club_messages_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"club_messages_edited_record": club_messages_edited_record},
    }
    return res


async def delete_club_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ClubMessages)
    query = query.filter(and_(models.ClubMessages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        club_messages_deleted = record_to_delete.to_dict()
    else:
        club_messages_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"club_messages_deleted": club_messages_deleted},
    }
    return res


async def get_hero_abilities_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.HeroAbilities)
    query = query.filter(and_(models.HeroAbilities.id == id))

    hero_abilities_one = query.first()

    hero_abilities_one = (
        (
            hero_abilities_one.to_dict()
            if hasattr(hero_abilities_one, "to_dict")
            else vars(hero_abilities_one)
        )
        if hero_abilities_one
        else hero_abilities_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hero_abilities_one": hero_abilities_one},
    }
    return res


async def post_hero_abilities(
    request: Request,
    db: Session,
    raw_data: schemas.PostHeroAbilities,
):
    hero_id: Union[int, float] = raw_data.hero_id
    ability_type: str = raw_data.ability_type
    name: str = raw_data.name
    description: str = raw_data.description
    unlock_level: Union[int, float] = raw_data.unlock_level
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "hero_id": hero_id,
        "description": description,
        "ability_type": ability_type,
        "unlock_level": unlock_level,
        "created_at_dt": created_at_dt,
    }
    new_hero_abilities = models.HeroAbilities(**record_to_be_added)
    db.add(new_hero_abilities)
    db.commit()
    db.refresh(new_hero_abilities)
    hero_abilities_inserted_record = new_hero_abilities.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hero_abilities_inserted_record": hero_abilities_inserted_record},
    }
    return res


async def put_hero_abilities_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutHeroAbilitiesId,
):
    id: str = raw_data.id
    hero_id: Union[int, float] = raw_data.hero_id
    ability_type: str = raw_data.ability_type
    name: str = raw_data.name
    description: str = raw_data.description
    unlock_level: Union[int, float] = raw_data.unlock_level
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.HeroAbilities)
    query = query.filter(and_(models.HeroAbilities.id == id))
    hero_abilities_edited_record = query.first()

    if hero_abilities_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "hero_id": hero_id,
            "description": description,
            "ability_type": ability_type,
            "unlock_level": unlock_level,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(hero_abilities_edited_record, key, value)

        db.commit()

        db.refresh(hero_abilities_edited_record)

        hero_abilities_edited_record = (
            hero_abilities_edited_record.to_dict()
            if hasattr(hero_abilities_edited_record, "to_dict")
            else vars(hero_abilities_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hero_abilities_edited_record": hero_abilities_edited_record},
    }
    return res


async def delete_hero_abilities_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.HeroAbilities)
    query = query.filter(and_(models.HeroAbilities.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        hero_abilities_deleted = record_to_delete.to_dict()
    else:
        hero_abilities_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hero_abilities_deleted": hero_abilities_deleted},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_battle_pass_seasons_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BattlePassSeasons)
    query = query.filter(and_(models.BattlePassSeasons.id == id))

    battle_pass_seasons_one = query.first()

    battle_pass_seasons_one = (
        (
            battle_pass_seasons_one.to_dict()
            if hasattr(battle_pass_seasons_one, "to_dict")
            else vars(battle_pass_seasons_one)
        )
        if battle_pass_seasons_one
        else battle_pass_seasons_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"battle_pass_seasons_one": battle_pass_seasons_one},
    }
    return res


async def post_battle_pass_seasons(
    request: Request,
    db: Session,
    raw_data: schemas.PostBattlePassSeasons,
):
    name: str = raw_data.name
    total_tiers: Union[int, float] = raw_data.total_tiers
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    ended_at_dt: str = convert_to_datetime(raw_data.ended_at_dt)
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "is_active": is_active,
        "ended_at_dt": ended_at_dt,
        "total_tiers": total_tiers,
        "created_at_dt": created_at_dt,
        "started_at_dt": started_at_dt,
    }
    new_battle_pass_seasons = models.BattlePassSeasons(**record_to_be_added)
    db.add(new_battle_pass_seasons)
    db.commit()
    db.refresh(new_battle_pass_seasons)
    battle_pass_seasons_inserted_record = new_battle_pass_seasons.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "battle_pass_seasons_inserted_record": battle_pass_seasons_inserted_record
        },
    }
    return res


async def put_battle_pass_seasons_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBattlePassSeasonsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    total_tiers: Union[int, float] = raw_data.total_tiers
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    ended_at_dt: str = convert_to_datetime(raw_data.ended_at_dt)
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.BattlePassSeasons)
    query = query.filter(and_(models.BattlePassSeasons.id == id))
    battle_pass_seasons_edited_record = query.first()

    if battle_pass_seasons_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "is_active": is_active,
            "ended_at_dt": ended_at_dt,
            "total_tiers": total_tiers,
            "created_at_dt": created_at_dt,
            "started_at_dt": started_at_dt,
        }.items():
            setattr(battle_pass_seasons_edited_record, key, value)

        db.commit()

        db.refresh(battle_pass_seasons_edited_record)

        battle_pass_seasons_edited_record = (
            battle_pass_seasons_edited_record.to_dict()
            if hasattr(battle_pass_seasons_edited_record, "to_dict")
            else vars(battle_pass_seasons_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "battle_pass_seasons_edited_record": battle_pass_seasons_edited_record
        },
    }
    return res


async def delete_battle_pass_seasons_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BattlePassSeasons)
    query = query.filter(and_(models.BattlePassSeasons.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        battle_pass_seasons_deleted = record_to_delete.to_dict()
    else:
        battle_pass_seasons_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"battle_pass_seasons_deleted": battle_pass_seasons_deleted},
    }
    return res


async def get_leaderboard_entries(
    request: Request,
    db: Session,
):

    query = db.query(models.LeaderboardEntries)

    leaderboard_entries_all = query.all()
    leaderboard_entries_all = (
        [new_data.to_dict() for new_data in leaderboard_entries_all]
        if leaderboard_entries_all
        else leaderboard_entries_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leaderboard_entries_all": leaderboard_entries_all},
    }
    return res


async def get_matches_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Matches)
    query = query.filter(and_(models.Matches.id == id))

    matches_one = query.first()

    matches_one = (
        (
            matches_one.to_dict()
            if hasattr(matches_one, "to_dict")
            else vars(matches_one)
        )
        if matches_one
        else matches_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"matches_one": matches_one},
    }
    return res


async def post_matches(
    request: Request,
    db: Session,
    raw_data: schemas.PostMatches,
):
    game_mode_id: Union[int, float] = raw_data.game_mode_id
    arena_id: Union[int, float] = raw_data.arena_id
    winning_team: str = raw_data.winning_team
    duration_seconds: Union[int, float] = raw_data.duration_seconds
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    ended_at_dt: str = convert_to_datetime(raw_data.ended_at_dt)

    record_to_be_added = {
        "arena_id": arena_id,
        "ended_at_dt": ended_at_dt,
        "game_mode_id": game_mode_id,
        "winning_team": winning_team,
        "started_at_dt": started_at_dt,
        "duration_seconds": duration_seconds,
    }
    new_matches = models.Matches(**record_to_be_added)
    db.add(new_matches)
    db.commit()
    db.refresh(new_matches)
    matches_inserted_record = new_matches.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"matches_inserted_record": matches_inserted_record},
    }
    return res


async def put_matches_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMatchesId,
):
    id: str = raw_data.id
    game_mode_id: Union[int, float] = raw_data.game_mode_id
    arena_id: Union[int, float] = raw_data.arena_id
    winning_team: str = raw_data.winning_team
    duration_seconds: Union[int, float] = raw_data.duration_seconds
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    ended_at_dt: str = convert_to_datetime(raw_data.ended_at_dt)

    query = db.query(models.Matches)
    query = query.filter(and_(models.Matches.id == id))
    matches_edited_record = query.first()

    if matches_edited_record:
        for key, value in {
            "id": id,
            "arena_id": arena_id,
            "ended_at_dt": ended_at_dt,
            "game_mode_id": game_mode_id,
            "winning_team": winning_team,
            "started_at_dt": started_at_dt,
            "duration_seconds": duration_seconds,
        }.items():
            setattr(matches_edited_record, key, value)

        db.commit()

        db.refresh(matches_edited_record)

        matches_edited_record = (
            matches_edited_record.to_dict()
            if hasattr(matches_edited_record, "to_dict")
            else vars(matches_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"matches_edited_record": matches_edited_record},
    }
    return res


async def delete_matches_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Matches)
    query = query.filter(and_(models.Matches.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        matches_deleted = record_to_delete.to_dict()
    else:
        matches_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"matches_deleted": matches_deleted},
    }
    return res


async def get_clubs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Clubs)
    query = query.filter(and_(models.Clubs.id == id))

    clubs_one = query.first()

    clubs_one = (
        (clubs_one.to_dict() if hasattr(clubs_one, "to_dict") else vars(clubs_one))
        if clubs_one
        else clubs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"clubs_one": clubs_one},
    }
    return res


async def post_clubs(
    request: Request,
    db: Session,
    raw_data: schemas.PostClubs,
):
    name: str = raw_data.name
    tag: str = raw_data.tag
    description: str = raw_data.description
    trophy_requirement: Union[int, float] = raw_data.trophy_requirement
    member_count: Union[int, float] = raw_data.member_count
    president_player_id: Union[int, float] = raw_data.president_player_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "tag": tag,
        "name": name,
        "description": description,
        "member_count": member_count,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "trophy_requirement": trophy_requirement,
        "president_player_id": president_player_id,
    }
    new_clubs = models.Clubs(**record_to_be_added)
    db.add(new_clubs)
    db.commit()
    db.refresh(new_clubs)
    clubs_inserted_record = new_clubs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"clubs_inserted_record": clubs_inserted_record},
    }
    return res


async def put_clubs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutClubsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    tag: str = raw_data.tag
    description: str = raw_data.description
    trophy_requirement: Union[int, float] = raw_data.trophy_requirement
    member_count: Union[int, float] = raw_data.member_count
    president_player_id: Union[int, float] = raw_data.president_player_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Clubs)
    query = query.filter(and_(models.Clubs.id == id))
    clubs_edited_record = query.first()

    if clubs_edited_record:
        for key, value in {
            "id": id,
            "tag": tag,
            "name": name,
            "description": description,
            "member_count": member_count,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "trophy_requirement": trophy_requirement,
            "president_player_id": president_player_id,
        }.items():
            setattr(clubs_edited_record, key, value)

        db.commit()

        db.refresh(clubs_edited_record)

        clubs_edited_record = (
            clubs_edited_record.to_dict()
            if hasattr(clubs_edited_record, "to_dict")
            else vars(clubs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"clubs_edited_record": clubs_edited_record},
    }
    return res


async def delete_clubs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Clubs)
    query = query.filter(and_(models.Clubs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        clubs_deleted = record_to_delete.to_dict()
    else:
        clubs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"clubs_deleted": clubs_deleted},
    }
    return res


async def get_hero_skins_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.HeroSkins)
    query = query.filter(and_(models.HeroSkins.id == id))

    hero_skins_one = query.first()

    hero_skins_one = (
        (
            hero_skins_one.to_dict()
            if hasattr(hero_skins_one, "to_dict")
            else vars(hero_skins_one)
        )
        if hero_skins_one
        else hero_skins_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hero_skins_one": hero_skins_one},
    }
    return res


async def post_hero_skins(
    request: Request,
    db: Session,
    raw_data: schemas.PostHeroSkins,
):
    hero_id: Union[int, float] = raw_data.hero_id
    name: str = raw_data.name
    skin_url: str = raw_data.skin_url
    gem_cost: Union[int, float] = raw_data.gem_cost
    coin_cost: Union[int, float] = raw_data.coin_cost
    is_default: Union[int, float] = raw_data.is_default
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "hero_id": hero_id,
        "gem_cost": gem_cost,
        "skin_url": skin_url,
        "coin_cost": coin_cost,
        "is_default": is_default,
        "created_at_dt": created_at_dt,
    }
    new_hero_skins = models.HeroSkins(**record_to_be_added)
    db.add(new_hero_skins)
    db.commit()
    db.refresh(new_hero_skins)
    hero_skins_inserted_record = new_hero_skins.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hero_skins_inserted_record": hero_skins_inserted_record},
    }
    return res


async def put_hero_skins_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutHeroSkinsId,
):
    id: str = raw_data.id
    hero_id: Union[int, float] = raw_data.hero_id
    name: str = raw_data.name
    skin_url: str = raw_data.skin_url
    gem_cost: Union[int, float] = raw_data.gem_cost
    coin_cost: Union[int, float] = raw_data.coin_cost
    is_default: Union[int, float] = raw_data.is_default
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.HeroSkins)
    query = query.filter(and_(models.HeroSkins.id == id))
    hero_skins_edited_record = query.first()

    if hero_skins_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "hero_id": hero_id,
            "gem_cost": gem_cost,
            "skin_url": skin_url,
            "coin_cost": coin_cost,
            "is_default": is_default,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(hero_skins_edited_record, key, value)

        db.commit()

        db.refresh(hero_skins_edited_record)

        hero_skins_edited_record = (
            hero_skins_edited_record.to_dict()
            if hasattr(hero_skins_edited_record, "to_dict")
            else vars(hero_skins_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hero_skins_edited_record": hero_skins_edited_record},
    }
    return res


async def delete_hero_skins_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.HeroSkins)
    query = query.filter(and_(models.HeroSkins.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        hero_skins_deleted = record_to_delete.to_dict()
    else:
        hero_skins_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"hero_skins_deleted": hero_skins_deleted},
    }
    return res


async def get_heroes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Heroes)
    query = query.filter(and_(models.Heroes.id == id))

    heroes_one = query.first()

    heroes_one = (
        (heroes_one.to_dict() if hasattr(heroes_one, "to_dict") else vars(heroes_one))
        if heroes_one
        else heroes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"heroes_one": heroes_one},
    }
    return res


async def post_heroes(
    request: Request,
    db: Session,
    raw_data: schemas.PostHeroes,
):
    name: str = raw_data.name
    rarity: str = raw_data.rarity
    primary_attack_description: str = convert_to_datetime(
        raw_data.primary_attack_description
    )
    super_description: str = raw_data.super_description
    base_health: Union[int, float] = raw_data.base_health
    base_damage: Union[int, float] = raw_data.base_damage
    unlock_cost: Union[int, float] = raw_data.unlock_cost
    portrait_url: str = raw_data.portrait_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "rarity": rarity,
        "base_damage": base_damage,
        "base_health": base_health,
        "unlock_cost": unlock_cost,
        "portrait_url": portrait_url,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "super_description": super_description,
        "primary_attack_description": primary_attack_description,
    }
    new_heroes = models.Heroes(**record_to_be_added)
    db.add(new_heroes)
    db.commit()
    db.refresh(new_heroes)
    heroes_inserted_record = new_heroes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"heroes_inserted_record": heroes_inserted_record},
    }
    return res


async def put_heroes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutHeroesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    rarity: str = raw_data.rarity
    primary_attack_description: str = convert_to_datetime(
        raw_data.primary_attack_description
    )
    super_description: str = raw_data.super_description
    base_health: Union[int, float] = raw_data.base_health
    base_damage: Union[int, float] = raw_data.base_damage
    unlock_cost: Union[int, float] = raw_data.unlock_cost
    portrait_url: str = raw_data.portrait_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Heroes)
    query = query.filter(and_(models.Heroes.id == id))
    heroes_edited_record = query.first()

    if heroes_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "rarity": rarity,
            "base_damage": base_damage,
            "base_health": base_health,
            "unlock_cost": unlock_cost,
            "portrait_url": portrait_url,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "super_description": super_description,
            "primary_attack_description": primary_attack_description,
        }.items():
            setattr(heroes_edited_record, key, value)

        db.commit()

        db.refresh(heroes_edited_record)

        heroes_edited_record = (
            heroes_edited_record.to_dict()
            if hasattr(heroes_edited_record, "to_dict")
            else vars(heroes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"heroes_edited_record": heroes_edited_record},
    }
    return res


async def delete_heroes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Heroes)
    query = query.filter(and_(models.Heroes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        heroes_deleted = record_to_delete.to_dict()
    else:
        heroes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"heroes_deleted": heroes_deleted},
    }
    return res


async def put_player_chest_openings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlayerChestOpeningsId,
):
    id: str = raw_data.id
    player_id: Union[int, float] = raw_data.player_id
    chest_id: Union[int, float] = raw_data.chest_id
    coins_received: Union[int, float] = raw_data.coins_received
    power_points_received: Union[int, float] = raw_data.power_points_received
    hero_received_id: Union[int, float] = raw_data.hero_received_id
    skin_received_id: Union[int, float] = raw_data.skin_received_id
    opened_at_dt: str = convert_to_datetime(raw_data.opened_at_dt)

    query = db.query(models.PlayerChestOpenings)
    query = query.filter(and_(models.PlayerChestOpenings.id == id))
    player_chest_openings_edited_record = query.first()

    if player_chest_openings_edited_record:
        for key, value in {
            "id": id,
            "chest_id": chest_id,
            "player_id": player_id,
            "opened_at_dt": opened_at_dt,
            "coins_received": coins_received,
            "hero_received_id": hero_received_id,
            "skin_received_id": skin_received_id,
            "power_points_received": power_points_received,
        }.items():
            setattr(player_chest_openings_edited_record, key, value)

        db.commit()

        db.refresh(player_chest_openings_edited_record)

        player_chest_openings_edited_record = (
            player_chest_openings_edited_record.to_dict()
            if hasattr(player_chest_openings_edited_record, "to_dict")
            else vars(player_chest_openings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "player_chest_openings_edited_record": player_chest_openings_edited_record
        },
    }
    return res


async def delete_player_chest_openings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerChestOpenings)
    query = query.filter(and_(models.PlayerChestOpenings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        player_chest_openings_deleted = record_to_delete.to_dict()
    else:
        player_chest_openings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_chest_openings_deleted": player_chest_openings_deleted},
    }
    return res


async def get_arena_spawn_points_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ArenaSpawnPoints)
    query = query.filter(and_(models.ArenaSpawnPoints.id == id))

    arena_spawn_points_one = query.first()

    arena_spawn_points_one = (
        (
            arena_spawn_points_one.to_dict()
            if hasattr(arena_spawn_points_one, "to_dict")
            else vars(arena_spawn_points_one)
        )
        if arena_spawn_points_one
        else arena_spawn_points_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"arena_spawn_points_one": arena_spawn_points_one},
    }
    return res


async def post_arena_spawn_points(
    request: Request,
    db: Session,
    raw_data: schemas.PostArenaSpawnPoints,
):
    arena_id: Union[int, float] = raw_data.arena_id
    team: str = raw_data.team
    spawn_x: float = raw_data.spawn_x
    spawn_y: float = raw_data.spawn_y
    spawn_index: Union[int, float] = raw_data.spawn_index

    record_to_be_added = {
        "team": team,
        "spawn_x": spawn_x,
        "spawn_y": spawn_y,
        "arena_id": arena_id,
        "spawn_index": spawn_index,
    }
    new_arena_spawn_points = models.ArenaSpawnPoints(**record_to_be_added)
    db.add(new_arena_spawn_points)
    db.commit()
    db.refresh(new_arena_spawn_points)
    arena_spawn_points_inserted_record = new_arena_spawn_points.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "arena_spawn_points_inserted_record": arena_spawn_points_inserted_record
        },
    }
    return res


async def put_arena_spawn_points_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutArenaSpawnPointsId,
):
    id: str = raw_data.id
    arena_id: Union[int, float] = raw_data.arena_id
    team: str = raw_data.team
    spawn_x: float = raw_data.spawn_x
    spawn_y: float = raw_data.spawn_y
    spawn_index: Union[int, float] = raw_data.spawn_index

    query = db.query(models.ArenaSpawnPoints)
    query = query.filter(and_(models.ArenaSpawnPoints.id == id))
    arena_spawn_points_edited_record = query.first()

    if arena_spawn_points_edited_record:
        for key, value in {
            "id": id,
            "team": team,
            "spawn_x": spawn_x,
            "spawn_y": spawn_y,
            "arena_id": arena_id,
            "spawn_index": spawn_index,
        }.items():
            setattr(arena_spawn_points_edited_record, key, value)

        db.commit()

        db.refresh(arena_spawn_points_edited_record)

        arena_spawn_points_edited_record = (
            arena_spawn_points_edited_record.to_dict()
            if hasattr(arena_spawn_points_edited_record, "to_dict")
            else vars(arena_spawn_points_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"arena_spawn_points_edited_record": arena_spawn_points_edited_record},
    }
    return res


async def delete_arena_spawn_points_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ArenaSpawnPoints)
    query = query.filter(and_(models.ArenaSpawnPoints.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        arena_spawn_points_deleted = record_to_delete.to_dict()
    else:
        arena_spawn_points_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"arena_spawn_points_deleted": arena_spawn_points_deleted},
    }
    return res


async def get_player_heroes(
    request: Request,
    db: Session,
):

    query = db.query(models.PlayerHeroes)

    player_heroes_all = query.all()
    player_heroes_all = (
        [new_data.to_dict() for new_data in player_heroes_all]
        if player_heroes_all
        else player_heroes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_heroes_all": player_heroes_all},
    }
    return res


async def put_chests_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutChestsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    chest_type: str = raw_data.chest_type
    gem_cost: Union[int, float] = raw_data.gem_cost
    coin_cost: Union[int, float] = raw_data.coin_cost
    power_points_min: Union[int, float] = raw_data.power_points_min
    power_points_max: Union[int, float] = raw_data.power_points_max
    coins_min: Union[int, float] = raw_data.coins_min
    coins_max: Union[int, float] = raw_data.coins_max
    hero_drop_chance: float = raw_data.hero_drop_chance
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Chests)
    query = query.filter(and_(models.Chests.id == id))
    chests_edited_record = query.first()

    if chests_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "gem_cost": gem_cost,
            "coin_cost": coin_cost,
            "coins_max": coins_max,
            "coins_min": coins_min,
            "chest_type": chest_type,
            "created_at_dt": created_at_dt,
            "hero_drop_chance": hero_drop_chance,
            "power_points_max": power_points_max,
            "power_points_min": power_points_min,
        }.items():
            setattr(chests_edited_record, key, value)

        db.commit()

        db.refresh(chests_edited_record)

        chests_edited_record = (
            chests_edited_record.to_dict()
            if hasattr(chests_edited_record, "to_dict")
            else vars(chests_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chests_edited_record": chests_edited_record},
    }
    return res


async def delete_chests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Chests)
    query = query.filter(and_(models.Chests.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        chests_deleted = record_to_delete.to_dict()
    else:
        chests_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chests_deleted": chests_deleted},
    }
    return res


async def get_leaderboard_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeaderboardEntries)
    query = query.filter(and_(models.LeaderboardEntries.id == id))

    leaderboard_entries_one = query.first()

    leaderboard_entries_one = (
        (
            leaderboard_entries_one.to_dict()
            if hasattr(leaderboard_entries_one, "to_dict")
            else vars(leaderboard_entries_one)
        )
        if leaderboard_entries_one
        else leaderboard_entries_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leaderboard_entries_one": leaderboard_entries_one},
    }
    return res


async def post_leaderboard_entries(
    request: Request,
    db: Session,
    raw_data: schemas.PostLeaderboardEntries,
):
    season_id: Union[int, float] = raw_data.season_id
    player_id: Union[int, float] = raw_data.player_id
    trophies: Union[int, float] = raw_data.trophies
    rank: Union[int, float] = raw_data.rank
    region: str = raw_data.region
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "rank": rank,
        "region": region,
        "trophies": trophies,
        "player_id": player_id,
        "season_id": season_id,
        "updated_at_dt": updated_at_dt,
    }
    new_leaderboard_entries = models.LeaderboardEntries(**record_to_be_added)
    db.add(new_leaderboard_entries)
    db.commit()
    db.refresh(new_leaderboard_entries)
    leaderboard_entries_inserted_record = new_leaderboard_entries.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "leaderboard_entries_inserted_record": leaderboard_entries_inserted_record
        },
    }
    return res


async def put_leaderboard_entries_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLeaderboardEntriesId,
):
    id: str = raw_data.id
    season_id: Union[int, float] = raw_data.season_id
    player_id: Union[int, float] = raw_data.player_id
    trophies: Union[int, float] = raw_data.trophies
    rank: Union[int, float] = raw_data.rank
    region: str = raw_data.region
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.LeaderboardEntries)
    query = query.filter(and_(models.LeaderboardEntries.id == id))
    leaderboard_entries_edited_record = query.first()

    if leaderboard_entries_edited_record:
        for key, value in {
            "id": id,
            "rank": rank,
            "region": region,
            "trophies": trophies,
            "player_id": player_id,
            "season_id": season_id,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(leaderboard_entries_edited_record, key, value)

        db.commit()

        db.refresh(leaderboard_entries_edited_record)

        leaderboard_entries_edited_record = (
            leaderboard_entries_edited_record.to_dict()
            if hasattr(leaderboard_entries_edited_record, "to_dict")
            else vars(leaderboard_entries_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "leaderboard_entries_edited_record": leaderboard_entries_edited_record
        },
    }
    return res


async def delete_leaderboard_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeaderboardEntries)
    query = query.filter(and_(models.LeaderboardEntries.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        leaderboard_entries_deleted = record_to_delete.to_dict()
    else:
        leaderboard_entries_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leaderboard_entries_deleted": leaderboard_entries_deleted},
    }
    return res


async def get_arenas_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Arenas)
    query = query.filter(and_(models.Arenas.id == id))

    arenas_one = query.first()

    arenas_one = (
        (arenas_one.to_dict() if hasattr(arenas_one, "to_dict") else vars(arenas_one))
        if arenas_one
        else arenas_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"arenas_one": arenas_one},
    }
    return res


async def post_arenas(
    request: Request,
    db: Session,
    raw_data: schemas.PostArenas,
):
    name: str = raw_data.name
    game_mode_id: Union[int, float] = raw_data.game_mode_id
    tile_set: str = raw_data.tile_set
    map_image_url: str = raw_data.map_image_url
    has_destructibles: Union[int, float] = raw_data.has_destructibles
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "tile_set": tile_set,
        "is_active": is_active,
        "game_mode_id": game_mode_id,
        "created_at_dt": created_at_dt,
        "map_image_url": map_image_url,
        "has_destructibles": has_destructibles,
    }
    new_arenas = models.Arenas(**record_to_be_added)
    db.add(new_arenas)
    db.commit()
    db.refresh(new_arenas)
    arenas_inserted_record = new_arenas.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"arenas_inserted_record": arenas_inserted_record},
    }
    return res


async def put_arenas_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutArenasId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    game_mode_id: Union[int, float] = raw_data.game_mode_id
    tile_set: str = raw_data.tile_set
    map_image_url: str = raw_data.map_image_url
    has_destructibles: Union[int, float] = raw_data.has_destructibles
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Arenas)
    query = query.filter(and_(models.Arenas.id == id))
    arenas_edited_record = query.first()

    if arenas_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "tile_set": tile_set,
            "is_active": is_active,
            "game_mode_id": game_mode_id,
            "created_at_dt": created_at_dt,
            "map_image_url": map_image_url,
            "has_destructibles": has_destructibles,
        }.items():
            setattr(arenas_edited_record, key, value)

        db.commit()

        db.refresh(arenas_edited_record)

        arenas_edited_record = (
            arenas_edited_record.to_dict()
            if hasattr(arenas_edited_record, "to_dict")
            else vars(arenas_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"arenas_edited_record": arenas_edited_record},
    }
    return res


async def delete_arenas_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Arenas)
    query = query.filter(and_(models.Arenas.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        arenas_deleted = record_to_delete.to_dict()
    else:
        arenas_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"arenas_deleted": arenas_deleted},
    }
    return res


async def get_club_members_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ClubMembers)
    query = query.filter(and_(models.ClubMembers.id == id))

    club_members_one = query.first()

    club_members_one = (
        (
            club_members_one.to_dict()
            if hasattr(club_members_one, "to_dict")
            else vars(club_members_one)
        )
        if club_members_one
        else club_members_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"club_members_one": club_members_one},
    }
    return res


async def post_club_members(
    request: Request,
    db: Session,
    raw_data: schemas.PostClubMembers,
):
    club_id: Union[int, float] = raw_data.club_id
    player_id: Union[int, float] = raw_data.player_id
    role: str = raw_data.role
    joined_at_dt: str = convert_to_datetime(raw_data.joined_at_dt)

    record_to_be_added = {
        "role": role,
        "club_id": club_id,
        "player_id": player_id,
        "joined_at_dt": joined_at_dt,
    }
    new_club_members = models.ClubMembers(**record_to_be_added)
    db.add(new_club_members)
    db.commit()
    db.refresh(new_club_members)
    club_members_inserted_record = new_club_members.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"club_members_inserted_record": club_members_inserted_record},
    }
    return res


async def put_club_members_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutClubMembersId,
):
    id: str = raw_data.id
    club_id: Union[int, float] = raw_data.club_id
    player_id: Union[int, float] = raw_data.player_id
    role: str = raw_data.role
    joined_at_dt: str = convert_to_datetime(raw_data.joined_at_dt)

    query = db.query(models.ClubMembers)
    query = query.filter(and_(models.ClubMembers.id == id))
    club_members_edited_record = query.first()

    if club_members_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "club_id": club_id,
            "player_id": player_id,
            "joined_at_dt": joined_at_dt,
        }.items():
            setattr(club_members_edited_record, key, value)

        db.commit()

        db.refresh(club_members_edited_record)

        club_members_edited_record = (
            club_members_edited_record.to_dict()
            if hasattr(club_members_edited_record, "to_dict")
            else vars(club_members_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"club_members_edited_record": club_members_edited_record},
    }
    return res


async def delete_club_members_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ClubMembers)
    query = query.filter(and_(models.ClubMembers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        club_members_deleted = record_to_delete.to_dict()
    else:
        club_members_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"club_members_deleted": club_members_deleted},
    }
    return res


async def get_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    notifications_one = query.first()

    notifications_one = (
        (
            notifications_one.to_dict()
            if hasattr(notifications_one, "to_dict")
            else vars(notifications_one)
        )
        if notifications_one
        else notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_one": notifications_one},
    }
    return res


async def post_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotifications,
):
    player_id: Union[int, float] = raw_data.player_id
    notification_type: str = raw_data.notification_type
    title: str = raw_data.title
    body: str = raw_data.body
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "body": body,
        "title": title,
        "is_read": is_read,
        "player_id": player_id,
        "created_at_dt": created_at_dt,
        "notification_type": notification_type,
    }
    new_notifications = models.Notifications(**record_to_be_added)
    db.add(new_notifications)
    db.commit()
    db.refresh(new_notifications)
    notifications_inserted_record = new_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_inserted_record": notifications_inserted_record},
    }
    return res


async def put_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationsId,
):
    id: str = raw_data.id
    player_id: Union[int, float] = raw_data.player_id
    notification_type: str = raw_data.notification_type
    title: str = raw_data.title
    body: str = raw_data.body
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))
    notifications_edited_record = query.first()

    if notifications_edited_record:
        for key, value in {
            "id": id,
            "body": body,
            "title": title,
            "is_read": is_read,
            "player_id": player_id,
            "created_at_dt": created_at_dt,
            "notification_type": notification_type,
        }.items():
            setattr(notifications_edited_record, key, value)

        db.commit()

        db.refresh(notifications_edited_record)

        notifications_edited_record = (
            notifications_edited_record.to_dict()
            if hasattr(notifications_edited_record, "to_dict")
            else vars(notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_edited_record": notifications_edited_record},
    }
    return res


async def delete_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notifications_deleted = record_to_delete.to_dict()
    else:
        notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_deleted": notifications_deleted},
    }
    return res


async def get_match_participants_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MatchParticipants)
    query = query.filter(and_(models.MatchParticipants.id == id))

    match_participants_one = query.first()

    match_participants_one = (
        (
            match_participants_one.to_dict()
            if hasattr(match_participants_one, "to_dict")
            else vars(match_participants_one)
        )
        if match_participants_one
        else match_participants_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"match_participants_one": match_participants_one},
    }
    return res


async def post_match_participants(
    request: Request,
    db: Session,
    raw_data: schemas.PostMatchParticipants,
):
    match_id: Union[int, float] = raw_data.match_id
    player_id: Union[int, float] = raw_data.player_id
    hero_id: Union[int, float] = raw_data.hero_id
    team: str = raw_data.team
    damage_dealt: Union[int, float] = raw_data.damage_dealt
    kills: Union[int, float] = raw_data.kills
    trophies_change: Union[int, float] = raw_data.trophies_change
    result: str = raw_data.result
    xp_earned: Union[int, float] = raw_data.xp_earned
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "team": team,
        "kills": kills,
        "result": result,
        "hero_id": hero_id,
        "match_id": match_id,
        "player_id": player_id,
        "xp_earned": xp_earned,
        "damage_dealt": damage_dealt,
        "created_at_dt": created_at_dt,
        "trophies_change": trophies_change,
    }
    new_match_participants = models.MatchParticipants(**record_to_be_added)
    db.add(new_match_participants)
    db.commit()
    db.refresh(new_match_participants)
    match_participants_inserted_record = new_match_participants.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "match_participants_inserted_record": match_participants_inserted_record
        },
    }
    return res


async def put_match_participants_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMatchParticipantsId,
):
    id: str = raw_data.id
    match_id: Union[int, float] = raw_data.match_id
    player_id: Union[int, float] = raw_data.player_id
    hero_id: Union[int, float] = raw_data.hero_id
    team: str = raw_data.team
    damage_dealt: Union[int, float] = raw_data.damage_dealt
    kills: Union[int, float] = raw_data.kills
    trophies_change: Union[int, float] = raw_data.trophies_change
    result: str = raw_data.result
    xp_earned: Union[int, float] = raw_data.xp_earned
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.MatchParticipants)
    query = query.filter(and_(models.MatchParticipants.id == id))
    match_participants_edited_record = query.first()

    if match_participants_edited_record:
        for key, value in {
            "id": id,
            "team": team,
            "kills": kills,
            "result": result,
            "hero_id": hero_id,
            "match_id": match_id,
            "player_id": player_id,
            "xp_earned": xp_earned,
            "damage_dealt": damage_dealt,
            "created_at_dt": created_at_dt,
            "trophies_change": trophies_change,
        }.items():
            setattr(match_participants_edited_record, key, value)

        db.commit()

        db.refresh(match_participants_edited_record)

        match_participants_edited_record = (
            match_participants_edited_record.to_dict()
            if hasattr(match_participants_edited_record, "to_dict")
            else vars(match_participants_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"match_participants_edited_record": match_participants_edited_record},
    }
    return res


async def delete_match_participants_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MatchParticipants)
    query = query.filter(and_(models.MatchParticipants.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        match_participants_deleted = record_to_delete.to_dict()
    else:
        match_participants_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"match_participants_deleted": match_participants_deleted},
    }
    return res


async def delete_player_friends_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerFriends)
    query = query.filter(and_(models.PlayerFriends.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        player_friends_deleted = record_to_delete.to_dict()
    else:
        player_friends_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_friends_deleted": player_friends_deleted},
    }
    return res


async def get_players_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Players)
    query = query.filter(and_(models.Players.id == id))

    players_one = query.first()

    players_one = (
        (
            players_one.to_dict()
            if hasattr(players_one, "to_dict")
            else vars(players_one)
        )
        if players_one
        else players_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"players_one": players_one},
    }
    return res


async def post_players(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlayers,
):
    user_id: Union[int, float] = raw_data.user_id
    username: str = raw_data.username
    avatar_url: str = raw_data.avatar_url
    total_trophies: Union[int, float] = raw_data.total_trophies
    gem_balance: Union[int, float] = raw_data.gem_balance
    coin_balance: Union[int, float] = raw_data.coin_balance
    battle_pass_tier: Union[int, float] = raw_data.battle_pass_tier
    club_id: Union[int, float] = raw_data.club_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "club_id": club_id,
        "user_id": user_id,
        "username": username,
        "avatar_url": avatar_url,
        "gem_balance": gem_balance,
        "coin_balance": coin_balance,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "total_trophies": total_trophies,
        "battle_pass_tier": battle_pass_tier,
    }
    new_players = models.Players(**record_to_be_added)
    db.add(new_players)
    db.commit()
    db.refresh(new_players)
    players_inserted_record = new_players.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"players_inserted_record": players_inserted_record},
    }
    return res


async def get_player_heroes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerHeroes)
    query = query.filter(and_(models.PlayerHeroes.id == id))

    player_heroes_one = query.first()

    player_heroes_one = (
        (
            player_heroes_one.to_dict()
            if hasattr(player_heroes_one, "to_dict")
            else vars(player_heroes_one)
        )
        if player_heroes_one
        else player_heroes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_heroes_one": player_heroes_one},
    }
    return res


async def post_player_heroes(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlayerHeroes,
):
    player_id: Union[int, float] = raw_data.player_id
    hero_id: Union[int, float] = raw_data.hero_id
    level: Union[int, float] = raw_data.level
    power_points: Union[int, float] = raw_data.power_points
    trophies: Union[int, float] = raw_data.trophies
    gadget_unlocked: Union[int, float] = raw_data.gadget_unlocked
    star_power_1_unlocked: Union[int, float] = raw_data.star_power_1_unlocked
    star_power_2_unlocked: Union[int, float] = raw_data.star_power_2_unlocked
    equipped_skin_id: Union[int, float] = raw_data.equipped_skin_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "level": level,
        "hero_id": hero_id,
        "trophies": trophies,
        "player_id": player_id,
        "power_points": power_points,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "gadget_unlocked": gadget_unlocked,
        "equipped_skin_id": equipped_skin_id,
        "star_power_1_unlocked": star_power_1_unlocked,
        "star_power_2_unlocked": star_power_2_unlocked,
    }
    new_player_heroes = models.PlayerHeroes(**record_to_be_added)
    db.add(new_player_heroes)
    db.commit()
    db.refresh(new_player_heroes)
    player_heroes_inserted_record = new_player_heroes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_heroes_inserted_record": player_heroes_inserted_record},
    }
    return res


async def post_player_purchases(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlayerPurchases,
):
    player_id: Union[int, float] = raw_data.player_id
    shop_item_id: Union[int, float] = raw_data.shop_item_id
    gems_spent: Union[int, float] = raw_data.gems_spent
    coins_spent: Union[int, float] = raw_data.coins_spent
    real_money_spent: float = raw_data.real_money_spent
    purchased_at_dt: str = convert_to_datetime(raw_data.purchased_at_dt)

    record_to_be_added = {
        "player_id": player_id,
        "gems_spent": gems_spent,
        "coins_spent": coins_spent,
        "shop_item_id": shop_item_id,
        "purchased_at_dt": purchased_at_dt,
        "real_money_spent": real_money_spent,
    }
    new_player_purchases = models.PlayerPurchases(**record_to_be_added)
    db.add(new_player_purchases)
    db.commit()
    db.refresh(new_player_purchases)
    player_purchases_inserted_record = new_player_purchases.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_purchases_inserted_record": player_purchases_inserted_record},
    }
    return res


async def get_player_battle_pass_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerBattlePass)
    query = query.filter(and_(models.PlayerBattlePass.id == id))

    player_battle_pass_one = query.first()

    player_battle_pass_one = (
        (
            player_battle_pass_one.to_dict()
            if hasattr(player_battle_pass_one, "to_dict")
            else vars(player_battle_pass_one)
        )
        if player_battle_pass_one
        else player_battle_pass_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_battle_pass_one": player_battle_pass_one},
    }
    return res


async def post_player_battle_pass(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlayerBattlePass,
):
    player_id: Union[int, float] = raw_data.player_id
    season_id: Union[int, float] = raw_data.season_id
    is_premium: Union[int, float] = raw_data.is_premium
    current_tier: Union[int, float] = raw_data.current_tier
    purchased_at_dt: str = convert_to_datetime(raw_data.purchased_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "player_id": player_id,
        "season_id": season_id,
        "is_premium": is_premium,
        "current_tier": current_tier,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "purchased_at_dt": purchased_at_dt,
    }
    new_player_battle_pass = models.PlayerBattlePass(**record_to_be_added)
    db.add(new_player_battle_pass)
    db.commit()
    db.refresh(new_player_battle_pass)
    player_battle_pass_inserted_record = new_player_battle_pass.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "player_battle_pass_inserted_record": player_battle_pass_inserted_record
        },
    }
    return res


async def put_player_battle_pass_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlayerBattlePassId,
):
    id: str = raw_data.id
    player_id: Union[int, float] = raw_data.player_id
    season_id: Union[int, float] = raw_data.season_id
    is_premium: Union[int, float] = raw_data.is_premium
    current_tier: Union[int, float] = raw_data.current_tier
    purchased_at_dt: str = convert_to_datetime(raw_data.purchased_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.PlayerBattlePass)
    query = query.filter(and_(models.PlayerBattlePass.id == id))
    player_battle_pass_edited_record = query.first()

    if player_battle_pass_edited_record:
        for key, value in {
            "id": id,
            "player_id": player_id,
            "season_id": season_id,
            "is_premium": is_premium,
            "current_tier": current_tier,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "purchased_at_dt": purchased_at_dt,
        }.items():
            setattr(player_battle_pass_edited_record, key, value)

        db.commit()

        db.refresh(player_battle_pass_edited_record)

        player_battle_pass_edited_record = (
            player_battle_pass_edited_record.to_dict()
            if hasattr(player_battle_pass_edited_record, "to_dict")
            else vars(player_battle_pass_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_battle_pass_edited_record": player_battle_pass_edited_record},
    }
    return res


async def delete_player_battle_pass_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerBattlePass)
    query = query.filter(and_(models.PlayerBattlePass.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        player_battle_pass_deleted = record_to_delete.to_dict()
    else:
        player_battle_pass_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_battle_pass_deleted": player_battle_pass_deleted},
    }
    return res


async def get_battle_pass_tiers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BattlePassTiers)
    query = query.filter(and_(models.BattlePassTiers.id == id))

    battle_pass_tiers_one = query.first()

    battle_pass_tiers_one = (
        (
            battle_pass_tiers_one.to_dict()
            if hasattr(battle_pass_tiers_one, "to_dict")
            else vars(battle_pass_tiers_one)
        )
        if battle_pass_tiers_one
        else battle_pass_tiers_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"battle_pass_tiers_one": battle_pass_tiers_one},
    }
    return res


async def post_battle_pass_tiers(
    request: Request,
    db: Session,
    raw_data: schemas.PostBattlePassTiers,
):
    season_id: Union[int, float] = raw_data.season_id
    tier_number: Union[int, float] = raw_data.tier_number
    is_premium: Union[int, float] = raw_data.is_premium
    reward_type: str = raw_data.reward_type
    reward_amount: Union[int, float] = raw_data.reward_amount
    reward_hero_id: Union[int, float] = raw_data.reward_hero_id
    reward_skin_id: Union[int, float] = raw_data.reward_skin_id

    record_to_be_added = {
        "season_id": season_id,
        "is_premium": is_premium,
        "reward_type": reward_type,
        "tier_number": tier_number,
        "reward_amount": reward_amount,
        "reward_hero_id": reward_hero_id,
        "reward_skin_id": reward_skin_id,
    }
    new_battle_pass_tiers = models.BattlePassTiers(**record_to_be_added)
    db.add(new_battle_pass_tiers)
    db.commit()
    db.refresh(new_battle_pass_tiers)
    battle_pass_tiers_inserted_record = new_battle_pass_tiers.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "battle_pass_tiers_inserted_record": battle_pass_tiers_inserted_record
        },
    }
    return res


async def put_battle_pass_tiers_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBattlePassTiersId,
):
    id: str = raw_data.id
    season_id: Union[int, float] = raw_data.season_id
    tier_number: Union[int, float] = raw_data.tier_number
    is_premium: Union[int, float] = raw_data.is_premium
    reward_type: str = raw_data.reward_type
    reward_amount: Union[int, float] = raw_data.reward_amount
    reward_hero_id: Union[int, float] = raw_data.reward_hero_id
    reward_skin_id: Union[int, float] = raw_data.reward_skin_id

    query = db.query(models.BattlePassTiers)
    query = query.filter(and_(models.BattlePassTiers.id == id))
    battle_pass_tiers_edited_record = query.first()

    if battle_pass_tiers_edited_record:
        for key, value in {
            "id": id,
            "season_id": season_id,
            "is_premium": is_premium,
            "reward_type": reward_type,
            "tier_number": tier_number,
            "reward_amount": reward_amount,
            "reward_hero_id": reward_hero_id,
            "reward_skin_id": reward_skin_id,
        }.items():
            setattr(battle_pass_tiers_edited_record, key, value)

        db.commit()

        db.refresh(battle_pass_tiers_edited_record)

        battle_pass_tiers_edited_record = (
            battle_pass_tiers_edited_record.to_dict()
            if hasattr(battle_pass_tiers_edited_record, "to_dict")
            else vars(battle_pass_tiers_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"battle_pass_tiers_edited_record": battle_pass_tiers_edited_record},
    }
    return res


async def delete_battle_pass_tiers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BattlePassTiers)
    query = query.filter(and_(models.BattlePassTiers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        battle_pass_tiers_deleted = record_to_delete.to_dict()
    else:
        battle_pass_tiers_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"battle_pass_tiers_deleted": battle_pass_tiers_deleted},
    }
    return res


async def get_players(
    request: Request,
    db: Session,
):

    query = db.query(models.Players)

    players_all = query.all()
    players_all = (
        [new_data.to_dict() for new_data in players_all] if players_all else players_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"players_all": players_all},
    }
    return res


async def put_shop_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutShopItemsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    item_type: str = raw_data.item_type
    gem_price: Union[int, float] = raw_data.gem_price
    real_money_price: float = raw_data.real_money_price
    hero_id: Union[int, float] = raw_data.hero_id
    skin_id: Union[int, float] = raw_data.skin_id
    gems_granted: Union[int, float] = raw_data.gems_granted
    coins_granted: Union[int, float] = raw_data.coins_granted
    is_daily_deal: Union[int, float] = raw_data.is_daily_deal
    is_active: Union[int, float] = raw_data.is_active
    available_from_dt: str = convert_to_datetime(raw_data.available_from_dt)
    available_until_dt: str = convert_to_datetime(raw_data.available_until_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ShopItems)
    query = query.filter(and_(models.ShopItems.id == id))
    shop_items_edited_record = query.first()

    if shop_items_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "hero_id": hero_id,
            "skin_id": skin_id,
            "gem_price": gem_price,
            "is_active": is_active,
            "item_type": item_type,
            "gems_granted": gems_granted,
            "coins_granted": coins_granted,
            "created_at_dt": created_at_dt,
            "is_daily_deal": is_daily_deal,
            "real_money_price": real_money_price,
            "available_from_dt": available_from_dt,
            "available_until_dt": available_until_dt,
        }.items():
            setattr(shop_items_edited_record, key, value)

        db.commit()

        db.refresh(shop_items_edited_record)

        shop_items_edited_record = (
            shop_items_edited_record.to_dict()
            if hasattr(shop_items_edited_record, "to_dict")
            else vars(shop_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_items_edited_record": shop_items_edited_record},
    }
    return res


async def delete_shop_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ShopItems)
    query = query.filter(and_(models.ShopItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        shop_items_deleted = record_to_delete.to_dict()
    else:
        shop_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_items_deleted": shop_items_deleted},
    }
    return res


async def put_players_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlayersId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    username: str = raw_data.username
    avatar_url: str = raw_data.avatar_url
    total_trophies: Union[int, float] = raw_data.total_trophies
    gem_balance: Union[int, float] = raw_data.gem_balance
    coin_balance: Union[int, float] = raw_data.coin_balance
    battle_pass_tier: Union[int, float] = raw_data.battle_pass_tier
    club_id: Union[int, float] = raw_data.club_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Players)
    query = query.filter(and_(models.Players.id == id))
    players_edited_record = query.first()

    if players_edited_record:
        for key, value in {
            "id": id,
            "club_id": club_id,
            "user_id": user_id,
            "username": username,
            "avatar_url": avatar_url,
            "gem_balance": gem_balance,
            "coin_balance": coin_balance,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "total_trophies": total_trophies,
            "battle_pass_tier": battle_pass_tier,
        }.items():
            setattr(players_edited_record, key, value)

        db.commit()

        db.refresh(players_edited_record)

        players_edited_record = (
            players_edited_record.to_dict()
            if hasattr(players_edited_record, "to_dict")
            else vars(players_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"players_edited_record": players_edited_record},
    }
    return res


async def delete_players_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Players)
    query = query.filter(and_(models.Players.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        players_deleted = record_to_delete.to_dict()
    else:
        players_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"players_deleted": players_deleted},
    }
    return res


async def put_player_heroes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlayerHeroesId,
):
    id: str = raw_data.id
    player_id: Union[int, float] = raw_data.player_id
    hero_id: Union[int, float] = raw_data.hero_id
    level: Union[int, float] = raw_data.level
    power_points: Union[int, float] = raw_data.power_points
    trophies: Union[int, float] = raw_data.trophies
    gadget_unlocked: Union[int, float] = raw_data.gadget_unlocked
    star_power_1_unlocked: Union[int, float] = raw_data.star_power_1_unlocked
    star_power_2_unlocked: Union[int, float] = raw_data.star_power_2_unlocked
    equipped_skin_id: Union[int, float] = raw_data.equipped_skin_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.PlayerHeroes)
    query = query.filter(and_(models.PlayerHeroes.id == id))
    player_heroes_edited_record = query.first()

    if player_heroes_edited_record:
        for key, value in {
            "id": id,
            "level": level,
            "hero_id": hero_id,
            "trophies": trophies,
            "player_id": player_id,
            "power_points": power_points,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "gadget_unlocked": gadget_unlocked,
            "equipped_skin_id": equipped_skin_id,
            "star_power_1_unlocked": star_power_1_unlocked,
            "star_power_2_unlocked": star_power_2_unlocked,
        }.items():
            setattr(player_heroes_edited_record, key, value)

        db.commit()

        db.refresh(player_heroes_edited_record)

        player_heroes_edited_record = (
            player_heroes_edited_record.to_dict()
            if hasattr(player_heroes_edited_record, "to_dict")
            else vars(player_heroes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_heroes_edited_record": player_heroes_edited_record},
    }
    return res


async def delete_player_heroes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerHeroes)
    query = query.filter(and_(models.PlayerHeroes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        player_heroes_deleted = record_to_delete.to_dict()
    else:
        player_heroes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_heroes_deleted": player_heroes_deleted},
    }
    return res


async def get_season_rewards_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SeasonRewards)
    query = query.filter(and_(models.SeasonRewards.id == id))

    season_rewards_one = query.first()

    season_rewards_one = (
        (
            season_rewards_one.to_dict()
            if hasattr(season_rewards_one, "to_dict")
            else vars(season_rewards_one)
        )
        if season_rewards_one
        else season_rewards_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"season_rewards_one": season_rewards_one},
    }
    return res


async def post_season_rewards(
    request: Request,
    db: Session,
    raw_data: schemas.PostSeasonRewards,
):
    season_id: Union[int, float] = raw_data.season_id
    rank_min: Union[int, float] = raw_data.rank_min
    rank_max: Union[int, float] = raw_data.rank_max
    reward_type: str = raw_data.reward_type
    reward_amount: Union[int, float] = raw_data.reward_amount
    reward_hero_id: Union[int, float] = raw_data.reward_hero_id
    reward_skin_id: Union[int, float] = raw_data.reward_skin_id

    record_to_be_added = {
        "rank_max": rank_max,
        "rank_min": rank_min,
        "season_id": season_id,
        "reward_type": reward_type,
        "reward_amount": reward_amount,
        "reward_hero_id": reward_hero_id,
        "reward_skin_id": reward_skin_id,
    }
    new_season_rewards = models.SeasonRewards(**record_to_be_added)
    db.add(new_season_rewards)
    db.commit()
    db.refresh(new_season_rewards)
    season_rewards_inserted_record = new_season_rewards.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"season_rewards_inserted_record": season_rewards_inserted_record},
    }
    return res


async def put_season_rewards_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSeasonRewardsId,
):
    id: str = raw_data.id
    season_id: Union[int, float] = raw_data.season_id
    rank_min: Union[int, float] = raw_data.rank_min
    rank_max: Union[int, float] = raw_data.rank_max
    reward_type: str = raw_data.reward_type
    reward_amount: Union[int, float] = raw_data.reward_amount
    reward_hero_id: Union[int, float] = raw_data.reward_hero_id
    reward_skin_id: Union[int, float] = raw_data.reward_skin_id

    query = db.query(models.SeasonRewards)
    query = query.filter(and_(models.SeasonRewards.id == id))
    season_rewards_edited_record = query.first()

    if season_rewards_edited_record:
        for key, value in {
            "id": id,
            "rank_max": rank_max,
            "rank_min": rank_min,
            "season_id": season_id,
            "reward_type": reward_type,
            "reward_amount": reward_amount,
            "reward_hero_id": reward_hero_id,
            "reward_skin_id": reward_skin_id,
        }.items():
            setattr(season_rewards_edited_record, key, value)

        db.commit()

        db.refresh(season_rewards_edited_record)

        season_rewards_edited_record = (
            season_rewards_edited_record.to_dict()
            if hasattr(season_rewards_edited_record, "to_dict")
            else vars(season_rewards_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"season_rewards_edited_record": season_rewards_edited_record},
    }
    return res


async def delete_season_rewards_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SeasonRewards)
    query = query.filter(and_(models.SeasonRewards.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        season_rewards_deleted = record_to_delete.to_dict()
    else:
        season_rewards_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"season_rewards_deleted": season_rewards_deleted},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def put_player_purchases_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlayerPurchasesId,
):
    id: str = raw_data.id
    player_id: Union[int, float] = raw_data.player_id
    shop_item_id: Union[int, float] = raw_data.shop_item_id
    gems_spent: Union[int, float] = raw_data.gems_spent
    coins_spent: Union[int, float] = raw_data.coins_spent
    real_money_spent: float = raw_data.real_money_spent
    purchased_at_dt: str = convert_to_datetime(raw_data.purchased_at_dt)

    query = db.query(models.PlayerPurchases)
    query = query.filter(and_(models.PlayerPurchases.id == id))
    player_purchases_edited_record = query.first()

    if player_purchases_edited_record:
        for key, value in {
            "id": id,
            "player_id": player_id,
            "gems_spent": gems_spent,
            "coins_spent": coins_spent,
            "shop_item_id": shop_item_id,
            "purchased_at_dt": purchased_at_dt,
            "real_money_spent": real_money_spent,
        }.items():
            setattr(player_purchases_edited_record, key, value)

        db.commit()

        db.refresh(player_purchases_edited_record)

        player_purchases_edited_record = (
            player_purchases_edited_record.to_dict()
            if hasattr(player_purchases_edited_record, "to_dict")
            else vars(player_purchases_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_purchases_edited_record": player_purchases_edited_record},
    }
    return res


async def delete_player_purchases_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerPurchases)
    query = query.filter(and_(models.PlayerPurchases.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        player_purchases_deleted = record_to_delete.to_dict()
    else:
        player_purchases_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_purchases_deleted": player_purchases_deleted},
    }
    return res
