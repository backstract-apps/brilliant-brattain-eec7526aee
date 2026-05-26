from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class ArenaSpawnPoints(BaseModel):
    arena_id: int
    team: str
    spawn_x: float
    spawn_y: float
    spawn_index: int


class ReadArenaSpawnPoints(BaseModel):
    arena_id: int
    team: str
    spawn_x: float
    spawn_y: float
    spawn_index: int
    class Config:
        from_attributes = True


class Arenas(BaseModel):
    name: str
    game_mode_id: int
    tile_set: Optional[str]=None
    map_image_url: Optional[str]=None
    has_destructibles: int
    is_active: int
    created_at_dt: Optional[Any]=None


class ReadArenas(BaseModel):
    name: str
    game_mode_id: int
    tile_set: Optional[str]=None
    map_image_url: Optional[str]=None
    has_destructibles: int
    is_active: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class BattlePassSeasons(BaseModel):
    name: str
    total_tiers: int
    started_at_dt: Any
    ended_at_dt: Any
    is_active: int
    created_at_dt: Optional[Any]=None


class ReadBattlePassSeasons(BaseModel):
    name: str
    total_tiers: int
    started_at_dt: Any
    ended_at_dt: Any
    is_active: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class BattlePassTiers(BaseModel):
    season_id: int
    tier_number: int
    is_premium: int
    reward_type: str
    reward_amount: int
    reward_hero_id: Optional[Union[int, float]]=None
    reward_skin_id: Optional[Union[int, float]]=None


class ReadBattlePassTiers(BaseModel):
    season_id: int
    tier_number: int
    is_premium: int
    reward_type: str
    reward_amount: int
    reward_hero_id: Optional[Union[int, float]]=None
    reward_skin_id: Optional[Union[int, float]]=None
    class Config:
        from_attributes = True


class Chests(BaseModel):
    name: str
    chest_type: str
    gem_cost: int
    coin_cost: int
    power_points_min: int
    power_points_max: int
    coins_min: int
    coins_max: int
    hero_drop_chance: float
    created_at_dt: Optional[Any]=None


class ReadChests(BaseModel):
    name: str
    chest_type: str
    gem_cost: int
    coin_cost: int
    power_points_min: int
    power_points_max: int
    coins_min: int
    coins_max: int
    hero_drop_chance: float
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ClubMembers(BaseModel):
    club_id: int
    player_id: int
    role: str
    joined_at_dt: Optional[Any]=None


class ReadClubMembers(BaseModel):
    club_id: int
    player_id: int
    role: str
    joined_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ClubMessages(BaseModel):
    club_id: int
    player_id: int
    message: str
    sent_at_dt: Optional[Any]=None


class ReadClubMessages(BaseModel):
    club_id: int
    player_id: int
    message: str
    sent_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Clubs(BaseModel):
    name: str
    tag: str
    description: Optional[str]=None
    trophy_requirement: int
    member_count: int
    president_player_id: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadClubs(BaseModel):
    name: str
    tag: str
    description: Optional[str]=None
    trophy_requirement: int
    member_count: int
    president_player_id: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GameModes(BaseModel):
    name: str
    description: Optional[str]=None
    max_players: int
    win_condition: str
    is_active: int
    created_at_dt: Optional[Any]=None


class ReadGameModes(BaseModel):
    name: str
    description: Optional[str]=None
    max_players: int
    win_condition: str
    is_active: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class HeroAbilities(BaseModel):
    hero_id: int
    ability_type: str
    name: str
    description: str
    unlock_level: int
    created_at_dt: Optional[Any]=None


class ReadHeroAbilities(BaseModel):
    hero_id: int
    ability_type: str
    name: str
    description: str
    unlock_level: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class HeroSkins(BaseModel):
    hero_id: int
    name: str
    skin_url: Optional[str]=None
    gem_cost: int
    coin_cost: int
    is_default: int
    created_at_dt: Optional[Any]=None


class ReadHeroSkins(BaseModel):
    hero_id: int
    name: str
    skin_url: Optional[str]=None
    gem_cost: int
    coin_cost: int
    is_default: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Heroes(BaseModel):
    name: str
    rarity: str
    primary_attack_description: str
    super_description: str
    base_health: int
    base_damage: int
    unlock_cost: int
    portrait_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadHeroes(BaseModel):
    name: str
    rarity: str
    primary_attack_description: str
    super_description: str
    base_health: int
    base_damage: int
    unlock_cost: int
    portrait_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class LeaderboardEntries(BaseModel):
    season_id: int
    player_id: int
    trophies: int
    rank: Optional[Union[int, float]]=None
    region: Optional[str]=None
    updated_at_dt: Optional[Any]=None


class ReadLeaderboardEntries(BaseModel):
    season_id: int
    player_id: int
    trophies: int
    rank: Optional[Union[int, float]]=None
    region: Optional[str]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class LeaderboardSeasons(BaseModel):
    name: str
    started_at_dt: Any
    ended_at_dt: Any
    is_active: int
    created_at_dt: Optional[Any]=None


class ReadLeaderboardSeasons(BaseModel):
    name: str
    started_at_dt: Any
    ended_at_dt: Any
    is_active: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MatchParticipants(BaseModel):
    match_id: int
    player_id: int
    hero_id: int
    team: str
    damage_dealt: int
    kills: int
    trophies_change: int
    result: str
    xp_earned: int
    created_at_dt: Optional[Any]=None


class ReadMatchParticipants(BaseModel):
    match_id: int
    player_id: int
    hero_id: int
    team: str
    damage_dealt: int
    kills: int
    trophies_change: int
    result: str
    xp_earned: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Matches(BaseModel):
    game_mode_id: int
    arena_id: int
    winning_team: Optional[str]=None
    duration_seconds: int
    started_at_dt: Optional[Any]=None
    ended_at_dt: Optional[Any]=None


class ReadMatches(BaseModel):
    game_mode_id: int
    arena_id: int
    winning_team: Optional[str]=None
    duration_seconds: int
    started_at_dt: Optional[Any]=None
    ended_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Notifications(BaseModel):
    player_id: int
    notification_type: str
    title: str
    body: str
    is_read: int
    created_at_dt: Optional[Any]=None


class ReadNotifications(BaseModel):
    player_id: int
    notification_type: str
    title: str
    body: str
    is_read: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlayerBattlePass(BaseModel):
    player_id: int
    season_id: int
    is_premium: int
    current_tier: int
    purchased_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPlayerBattlePass(BaseModel):
    player_id: int
    season_id: int
    is_premium: int
    current_tier: int
    purchased_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlayerChestOpenings(BaseModel):
    player_id: int
    chest_id: int
    coins_received: int
    power_points_received: int
    hero_received_id: Optional[Union[int, float]]=None
    skin_received_id: Optional[Union[int, float]]=None
    opened_at_dt: Optional[Any]=None


class ReadPlayerChestOpenings(BaseModel):
    player_id: int
    chest_id: int
    coins_received: int
    power_points_received: int
    hero_received_id: Optional[Union[int, float]]=None
    skin_received_id: Optional[Union[int, float]]=None
    opened_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlayerFriends(BaseModel):
    player_id: int
    friend_player_id: int
    status: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPlayerFriends(BaseModel):
    player_id: int
    friend_player_id: int
    status: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlayerHeroes(BaseModel):
    player_id: int
    hero_id: int
    level: int
    power_points: int
    trophies: int
    gadget_unlocked: int
    star_power_1_unlocked: int
    star_power_2_unlocked: int
    equipped_skin_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPlayerHeroes(BaseModel):
    player_id: int
    hero_id: int
    level: int
    power_points: int
    trophies: int
    gadget_unlocked: int
    star_power_1_unlocked: int
    star_power_2_unlocked: int
    equipped_skin_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlayerPurchases(BaseModel):
    player_id: int
    shop_item_id: int
    gems_spent: int
    coins_spent: int
    real_money_spent: float
    purchased_at_dt: Optional[Any]=None


class ReadPlayerPurchases(BaseModel):
    player_id: int
    shop_item_id: int
    gems_spent: int
    coins_spent: int
    real_money_spent: float
    purchased_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Players(BaseModel):
    user_id: int
    username: str
    avatar_url: Optional[str]=None
    total_trophies: int
    gem_balance: int
    coin_balance: int
    battle_pass_tier: int
    club_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPlayers(BaseModel):
    user_id: int
    username: str
    avatar_url: Optional[str]=None
    total_trophies: int
    gem_balance: int
    coin_balance: int
    battle_pass_tier: int
    club_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SeasonRewards(BaseModel):
    season_id: int
    rank_min: int
    rank_max: int
    reward_type: str
    reward_amount: int
    reward_hero_id: Optional[Union[int, float]]=None
    reward_skin_id: Optional[Union[int, float]]=None


class ReadSeasonRewards(BaseModel):
    season_id: int
    rank_min: int
    rank_max: int
    reward_type: str
    reward_amount: int
    reward_hero_id: Optional[Union[int, float]]=None
    reward_skin_id: Optional[Union[int, float]]=None
    class Config:
        from_attributes = True


class ShopItems(BaseModel):
    name: str
    item_type: str
    gem_price: int
    real_money_price: float
    hero_id: Optional[Union[int, float]]=None
    skin_id: Optional[Union[int, float]]=None
    gems_granted: int
    coins_granted: int
    is_daily_deal: int
    is_active: int
    available_from_dt: Optional[Any]=None
    available_until_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadShopItems(BaseModel):
    name: str
    item_type: str
    gem_price: int
    real_money_price: float
    hero_id: Optional[Union[int, float]]=None
    skin_id: Optional[Union[int, float]]=None
    gems_granted: int
    coins_granted: int
    is_daily_deal: int
    is_active: int
    available_from_dt: Optional[Any]=None
    available_until_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PutPlayerFriendsId(BaseModel):
    id: str = Field(..., max_length=100)
    player_id: Union[int, float] = Field(...)
    friend_player_id: Union[int, float] = Field(...)
    status: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGameModes(BaseModel):
    name: str = Field(..., max_length=50)
    description: Optional[str]=None
    max_players: Union[int, float] = Field(...)
    win_condition: str = Field(..., max_length=100)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlayerChestOpenings(BaseModel):
    player_id: Union[int, float] = Field(...)
    chest_id: Union[int, float] = Field(...)
    coins_received: Union[int, float] = Field(...)
    power_points_received: Union[int, float] = Field(...)
    hero_received_id: Optional[Union[int, float]]=None
    skin_received_id: Optional[Union[int, float]]=None
    opened_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostShopItems(BaseModel):
    name: str = Field(..., max_length=100)
    item_type: str = Field(..., max_length=30)
    gem_price: Union[int, float] = Field(...)
    real_money_price: Any = Field(...)
    hero_id: Optional[Union[int, float]]=None
    skin_id: Optional[Union[int, float]]=None
    gems_granted: Union[int, float] = Field(...)
    coins_granted: Union[int, float] = Field(...)
    is_daily_deal: Union[int, float] = Field(...)
    is_active: Union[int, float] = Field(...)
    available_from_dt: Optional[str]=None
    available_until_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostChests(BaseModel):
    name: str = Field(..., max_length=100)
    chest_type: str = Field(..., max_length=30)
    gem_cost: Union[int, float] = Field(...)
    coin_cost: Union[int, float] = Field(...)
    power_points_min: Union[int, float] = Field(...)
    power_points_max: Union[int, float] = Field(...)
    coins_min: Union[int, float] = Field(...)
    coins_max: Union[int, float] = Field(...)
    hero_drop_chance: Any = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostLeaderboardSeasons(BaseModel):
    name: str = Field(..., max_length=100)
    started_at_dt: str = Field(..., max_length=100)
    ended_at_dt: str = Field(..., max_length=100)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutLeaderboardSeasonsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    started_at_dt: str = Field(..., max_length=100)
    ended_at_dt: str = Field(..., max_length=100)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGameModesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=50)
    description: Optional[str]=None
    max_players: Union[int, float] = Field(...)
    win_condition: str = Field(..., max_length=100)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlayerFriends(BaseModel):
    player_id: Union[int, float] = Field(...)
    friend_player_id: Union[int, float] = Field(...)
    status: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostClubMessages(BaseModel):
    club_id: Union[int, float] = Field(...)
    player_id: Union[int, float] = Field(...)
    message: str = Field(..., max_length=100)
    sent_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutClubMessagesId(BaseModel):
    id: str = Field(..., max_length=100)
    club_id: Union[int, float] = Field(...)
    player_id: Union[int, float] = Field(...)
    message: str = Field(..., max_length=100)
    sent_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostHeroAbilities(BaseModel):
    hero_id: Union[int, float] = Field(...)
    ability_type: str = Field(..., max_length=20)
    name: str = Field(..., max_length=100)
    description: str = Field(..., max_length=100)
    unlock_level: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutHeroAbilitiesId(BaseModel):
    id: str = Field(..., max_length=100)
    hero_id: Union[int, float] = Field(...)
    ability_type: str = Field(..., max_length=20)
    name: str = Field(..., max_length=100)
    description: str = Field(..., max_length=100)
    unlock_level: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBattlePassSeasons(BaseModel):
    name: str = Field(..., max_length=100)
    total_tiers: Union[int, float] = Field(...)
    started_at_dt: str = Field(..., max_length=100)
    ended_at_dt: str = Field(..., max_length=100)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBattlePassSeasonsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    total_tiers: Union[int, float] = Field(...)
    started_at_dt: str = Field(..., max_length=100)
    ended_at_dt: str = Field(..., max_length=100)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMatches(BaseModel):
    game_mode_id: Union[int, float] = Field(...)
    arena_id: Union[int, float] = Field(...)
    winning_team: Optional[str]=None
    duration_seconds: Union[int, float] = Field(...)
    started_at_dt: Optional[str]=None
    ended_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMatchesId(BaseModel):
    id: str = Field(..., max_length=100)
    game_mode_id: Union[int, float] = Field(...)
    arena_id: Union[int, float] = Field(...)
    winning_team: Optional[str]=None
    duration_seconds: Union[int, float] = Field(...)
    started_at_dt: Optional[str]=None
    ended_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostClubs(BaseModel):
    name: str = Field(..., max_length=100)
    tag: str = Field(..., max_length=20)
    description: Optional[str]=None
    trophy_requirement: Union[int, float] = Field(...)
    member_count: Union[int, float] = Field(...)
    president_player_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutClubsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    tag: str = Field(..., max_length=20)
    description: Optional[str]=None
    trophy_requirement: Union[int, float] = Field(...)
    member_count: Union[int, float] = Field(...)
    president_player_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostHeroSkins(BaseModel):
    hero_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    skin_url: Optional[str]=None
    gem_cost: Union[int, float] = Field(...)
    coin_cost: Union[int, float] = Field(...)
    is_default: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutHeroSkinsId(BaseModel):
    id: str = Field(..., max_length=100)
    hero_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    skin_url: Optional[str]=None
    gem_cost: Union[int, float] = Field(...)
    coin_cost: Union[int, float] = Field(...)
    is_default: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostHeroes(BaseModel):
    name: str = Field(..., max_length=100)
    rarity: str = Field(..., max_length=20)
    primary_attack_description: str = Field(..., max_length=100)
    super_description: str = Field(..., max_length=100)
    base_health: Union[int, float] = Field(...)
    base_damage: Union[int, float] = Field(...)
    unlock_cost: Union[int, float] = Field(...)
    portrait_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutHeroesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    rarity: str = Field(..., max_length=20)
    primary_attack_description: str = Field(..., max_length=100)
    super_description: str = Field(..., max_length=100)
    base_health: Union[int, float] = Field(...)
    base_damage: Union[int, float] = Field(...)
    unlock_cost: Union[int, float] = Field(...)
    portrait_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlayerChestOpeningsId(BaseModel):
    id: str = Field(..., max_length=100)
    player_id: Union[int, float] = Field(...)
    chest_id: Union[int, float] = Field(...)
    coins_received: Union[int, float] = Field(...)
    power_points_received: Union[int, float] = Field(...)
    hero_received_id: Optional[Union[int, float]]=None
    skin_received_id: Optional[Union[int, float]]=None
    opened_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostArenaSpawnPoints(BaseModel):
    arena_id: Union[int, float] = Field(...)
    team: str = Field(..., max_length=10)
    spawn_x: Any = Field(...)
    spawn_y: Any = Field(...)
    spawn_index: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PutArenaSpawnPointsId(BaseModel):
    id: str = Field(..., max_length=100)
    arena_id: Union[int, float] = Field(...)
    team: str = Field(..., max_length=10)
    spawn_x: Any = Field(...)
    spawn_y: Any = Field(...)
    spawn_index: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PutChestsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    chest_type: str = Field(..., max_length=30)
    gem_cost: Union[int, float] = Field(...)
    coin_cost: Union[int, float] = Field(...)
    power_points_min: Union[int, float] = Field(...)
    power_points_max: Union[int, float] = Field(...)
    coins_min: Union[int, float] = Field(...)
    coins_max: Union[int, float] = Field(...)
    hero_drop_chance: Any = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostLeaderboardEntries(BaseModel):
    season_id: Union[int, float] = Field(...)
    player_id: Union[int, float] = Field(...)
    trophies: Union[int, float] = Field(...)
    rank: Optional[Union[int, float]]=None
    region: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutLeaderboardEntriesId(BaseModel):
    id: str = Field(..., max_length=100)
    season_id: Union[int, float] = Field(...)
    player_id: Union[int, float] = Field(...)
    trophies: Union[int, float] = Field(...)
    rank: Optional[Union[int, float]]=None
    region: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostArenas(BaseModel):
    name: str = Field(..., max_length=100)
    game_mode_id: Union[int, float] = Field(...)
    tile_set: Optional[str]=None
    map_image_url: Optional[str]=None
    has_destructibles: Union[int, float] = Field(...)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutArenasId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    game_mode_id: Union[int, float] = Field(...)
    tile_set: Optional[str]=None
    map_image_url: Optional[str]=None
    has_destructibles: Union[int, float] = Field(...)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostClubMembers(BaseModel):
    club_id: Union[int, float] = Field(...)
    player_id: Union[int, float] = Field(...)
    role: str = Field(..., max_length=20)
    joined_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutClubMembersId(BaseModel):
    id: str = Field(..., max_length=100)
    club_id: Union[int, float] = Field(...)
    player_id: Union[int, float] = Field(...)
    role: str = Field(..., max_length=20)
    joined_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotifications(BaseModel):
    player_id: Union[int, float] = Field(...)
    notification_type: str = Field(..., max_length=50)
    title: str = Field(..., max_length=200)
    body: str = Field(..., max_length=100)
    is_read: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    player_id: Union[int, float] = Field(...)
    notification_type: str = Field(..., max_length=50)
    title: str = Field(..., max_length=200)
    body: str = Field(..., max_length=100)
    is_read: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMatchParticipants(BaseModel):
    match_id: Union[int, float] = Field(...)
    player_id: Union[int, float] = Field(...)
    hero_id: Union[int, float] = Field(...)
    team: str = Field(..., max_length=10)
    damage_dealt: Union[int, float] = Field(...)
    kills: Union[int, float] = Field(...)
    trophies_change: Union[int, float] = Field(...)
    result: str = Field(..., max_length=10)
    xp_earned: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMatchParticipantsId(BaseModel):
    id: str = Field(..., max_length=100)
    match_id: Union[int, float] = Field(...)
    player_id: Union[int, float] = Field(...)
    hero_id: Union[int, float] = Field(...)
    team: str = Field(..., max_length=10)
    damage_dealt: Union[int, float] = Field(...)
    kills: Union[int, float] = Field(...)
    trophies_change: Union[int, float] = Field(...)
    result: str = Field(..., max_length=10)
    xp_earned: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlayers(BaseModel):
    user_id: Union[int, float] = Field(...)
    username: str = Field(..., max_length=50)
    avatar_url: Optional[str]=None
    total_trophies: Union[int, float] = Field(...)
    gem_balance: Union[int, float] = Field(...)
    coin_balance: Union[int, float] = Field(...)
    battle_pass_tier: Union[int, float] = Field(...)
    club_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlayerHeroes(BaseModel):
    player_id: Union[int, float] = Field(...)
    hero_id: Union[int, float] = Field(...)
    level: Union[int, float] = Field(...)
    power_points: Union[int, float] = Field(...)
    trophies: Union[int, float] = Field(...)
    gadget_unlocked: Union[int, float] = Field(...)
    star_power_1_unlocked: Union[int, float] = Field(...)
    star_power_2_unlocked: Union[int, float] = Field(...)
    equipped_skin_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlayerPurchases(BaseModel):
    player_id: Union[int, float] = Field(...)
    shop_item_id: Union[int, float] = Field(...)
    gems_spent: Union[int, float] = Field(...)
    coins_spent: Union[int, float] = Field(...)
    real_money_spent: Any = Field(...)
    purchased_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlayerBattlePass(BaseModel):
    player_id: Union[int, float] = Field(...)
    season_id: Union[int, float] = Field(...)
    is_premium: Union[int, float] = Field(...)
    current_tier: Union[int, float] = Field(...)
    purchased_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlayerBattlePassId(BaseModel):
    id: str = Field(..., max_length=100)
    player_id: Union[int, float] = Field(...)
    season_id: Union[int, float] = Field(...)
    is_premium: Union[int, float] = Field(...)
    current_tier: Union[int, float] = Field(...)
    purchased_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBattlePassTiers(BaseModel):
    season_id: Union[int, float] = Field(...)
    tier_number: Union[int, float] = Field(...)
    is_premium: Union[int, float] = Field(...)
    reward_type: str = Field(..., max_length=30)
    reward_amount: Union[int, float] = Field(...)
    reward_hero_id: Optional[Union[int, float]]=None
    reward_skin_id: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PutBattlePassTiersId(BaseModel):
    id: str = Field(..., max_length=100)
    season_id: Union[int, float] = Field(...)
    tier_number: Union[int, float] = Field(...)
    is_premium: Union[int, float] = Field(...)
    reward_type: str = Field(..., max_length=30)
    reward_amount: Union[int, float] = Field(...)
    reward_hero_id: Optional[Union[int, float]]=None
    reward_skin_id: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PutShopItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    item_type: str = Field(..., max_length=30)
    gem_price: Union[int, float] = Field(...)
    real_money_price: Any = Field(...)
    hero_id: Optional[Union[int, float]]=None
    skin_id: Optional[Union[int, float]]=None
    gems_granted: Union[int, float] = Field(...)
    coins_granted: Union[int, float] = Field(...)
    is_daily_deal: Union[int, float] = Field(...)
    is_active: Union[int, float] = Field(...)
    available_from_dt: Optional[str]=None
    available_until_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlayersId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    username: str = Field(..., max_length=50)
    avatar_url: Optional[str]=None
    total_trophies: Union[int, float] = Field(...)
    gem_balance: Union[int, float] = Field(...)
    coin_balance: Union[int, float] = Field(...)
    battle_pass_tier: Union[int, float] = Field(...)
    club_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlayerHeroesId(BaseModel):
    id: str = Field(..., max_length=100)
    player_id: Union[int, float] = Field(...)
    hero_id: Union[int, float] = Field(...)
    level: Union[int, float] = Field(...)
    power_points: Union[int, float] = Field(...)
    trophies: Union[int, float] = Field(...)
    gadget_unlocked: Union[int, float] = Field(...)
    star_power_1_unlocked: Union[int, float] = Field(...)
    star_power_2_unlocked: Union[int, float] = Field(...)
    equipped_skin_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSeasonRewards(BaseModel):
    season_id: Union[int, float] = Field(...)
    rank_min: Union[int, float] = Field(...)
    rank_max: Union[int, float] = Field(...)
    reward_type: str = Field(..., max_length=30)
    reward_amount: Union[int, float] = Field(...)
    reward_hero_id: Optional[Union[int, float]]=None
    reward_skin_id: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PutSeasonRewardsId(BaseModel):
    id: str = Field(..., max_length=100)
    season_id: Union[int, float] = Field(...)
    rank_min: Union[int, float] = Field(...)
    rank_max: Union[int, float] = Field(...)
    reward_type: str = Field(..., max_length=30)
    reward_amount: Union[int, float] = Field(...)
    reward_hero_id: Optional[Union[int, float]]=None
    reward_skin_id: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlayerPurchasesId(BaseModel):
    id: str = Field(..., max_length=100)
    player_id: Union[int, float] = Field(...)
    shop_item_id: Union[int, float] = Field(...)
    gems_spent: Union[int, float] = Field(...)
    coins_spent: Union[int, float] = Field(...)
    real_money_spent: Any = Field(...)
    purchased_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetGameModesIdQueryParams(BaseModel):
    """Query parameter validation for get_game_modes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlayerChestOpeningsIdQueryParams(BaseModel):
    """Query parameter validation for get_player_chest_openings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetShopItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_shop_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlayerPurchasesIdQueryParams(BaseModel):
    """Query parameter validation for get_player_purchases_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetChestsIdQueryParams(BaseModel):
    """Query parameter validation for get_chests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetLeaderboardSeasonsIdQueryParams(BaseModel):
    """Query parameter validation for get_leaderboard_seasons_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLeaderboardSeasonsIdQueryParams(BaseModel):
    """Query parameter validation for delete_leaderboard_seasons_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGameModesIdQueryParams(BaseModel):
    """Query parameter validation for delete_game_modes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlayerFriendsIdQueryParams(BaseModel):
    """Query parameter validation for get_player_friends_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetClubMessagesIdQueryParams(BaseModel):
    """Query parameter validation for get_club_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteClubMessagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_club_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetHeroAbilitiesIdQueryParams(BaseModel):
    """Query parameter validation for get_hero_abilities_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteHeroAbilitiesIdQueryParams(BaseModel):
    """Query parameter validation for delete_hero_abilities_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBattlePassSeasonsIdQueryParams(BaseModel):
    """Query parameter validation for get_battle_pass_seasons_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBattlePassSeasonsIdQueryParams(BaseModel):
    """Query parameter validation for delete_battle_pass_seasons_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMatchesIdQueryParams(BaseModel):
    """Query parameter validation for get_matches_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMatchesIdQueryParams(BaseModel):
    """Query parameter validation for delete_matches_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetClubsIdQueryParams(BaseModel):
    """Query parameter validation for get_clubs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteClubsIdQueryParams(BaseModel):
    """Query parameter validation for delete_clubs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetHeroSkinsIdQueryParams(BaseModel):
    """Query parameter validation for get_hero_skins_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteHeroSkinsIdQueryParams(BaseModel):
    """Query parameter validation for delete_hero_skins_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetHeroesIdQueryParams(BaseModel):
    """Query parameter validation for get_heroes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteHeroesIdQueryParams(BaseModel):
    """Query parameter validation for delete_heroes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlayerChestOpeningsIdQueryParams(BaseModel):
    """Query parameter validation for delete_player_chest_openings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetArenaSpawnPointsIdQueryParams(BaseModel):
    """Query parameter validation for get_arena_spawn_points_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteArenaSpawnPointsIdQueryParams(BaseModel):
    """Query parameter validation for delete_arena_spawn_points_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteChestsIdQueryParams(BaseModel):
    """Query parameter validation for delete_chests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetLeaderboardEntriesIdQueryParams(BaseModel):
    """Query parameter validation for get_leaderboard_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLeaderboardEntriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_leaderboard_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetArenasIdQueryParams(BaseModel):
    """Query parameter validation for get_arenas_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteArenasIdQueryParams(BaseModel):
    """Query parameter validation for delete_arenas_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetClubMembersIdQueryParams(BaseModel):
    """Query parameter validation for get_club_members_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteClubMembersIdQueryParams(BaseModel):
    """Query parameter validation for delete_club_members_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMatchParticipantsIdQueryParams(BaseModel):
    """Query parameter validation for get_match_participants_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMatchParticipantsIdQueryParams(BaseModel):
    """Query parameter validation for delete_match_participants_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlayerFriendsIdQueryParams(BaseModel):
    """Query parameter validation for delete_player_friends_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlayersIdQueryParams(BaseModel):
    """Query parameter validation for get_players_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlayerHeroesIdQueryParams(BaseModel):
    """Query parameter validation for get_player_heroes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlayerBattlePassIdQueryParams(BaseModel):
    """Query parameter validation for get_player_battle_pass_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlayerBattlePassIdQueryParams(BaseModel):
    """Query parameter validation for delete_player_battle_pass_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBattlePassTiersIdQueryParams(BaseModel):
    """Query parameter validation for get_battle_pass_tiers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBattlePassTiersIdQueryParams(BaseModel):
    """Query parameter validation for delete_battle_pass_tiers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteShopItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_shop_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlayersIdQueryParams(BaseModel):
    """Query parameter validation for delete_players_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlayerHeroesIdQueryParams(BaseModel):
    """Query parameter validation for delete_player_heroes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSeasonRewardsIdQueryParams(BaseModel):
    """Query parameter validation for get_season_rewards_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSeasonRewardsIdQueryParams(BaseModel):
    """Query parameter validation for delete_season_rewards_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlayerPurchasesIdQueryParams(BaseModel):
    """Query parameter validation for delete_player_purchases_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
