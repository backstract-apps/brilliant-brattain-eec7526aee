from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class ArenaSpawnPoints(Base):
    __tablename__ = "arena_spawn_points"

    id = Column(Integer, primary_key=True, autoincrement=True)
    arena_id = Column(Integer)
    team = Column(String)
    spawn_x = Column(Float)
    spawn_y = Column(Float)
    spawn_index = Column(Integer)


class Arenas(Base):
    __tablename__ = "arenas"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    game_mode_id = Column(Integer)
    tile_set = Column(String, nullable=True)
    map_image_url = Column(String, nullable=True)
    has_destructibles = Column(Integer)
    is_active = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class BattlePassSeasons(Base):
    __tablename__ = "battle_pass_seasons"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    total_tiers = Column(Integer)
    started_at_dt = Column(DateTime, server_default=text_sql("now()"))
    ended_at_dt = Column(DateTime, server_default=text_sql("now()"))
    is_active = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class BattlePassTiers(Base):
    __tablename__ = "battle_pass_tiers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    season_id = Column(Integer)
    tier_number = Column(Integer)
    is_premium = Column(Integer)
    reward_type = Column(String)
    reward_amount = Column(Integer)
    reward_hero_id = Column(Integer, nullable=True)
    reward_skin_id = Column(Integer, nullable=True)


class Chests(Base):
    __tablename__ = "chests"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    chest_type = Column(String)
    gem_cost = Column(Integer)
    coin_cost = Column(Integer)
    power_points_min = Column(Integer)
    power_points_max = Column(Integer)
    coins_min = Column(Integer)
    coins_max = Column(Integer)
    hero_drop_chance = Column(Float)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ClubMembers(Base):
    __tablename__ = "club_members"

    id = Column(Integer, primary_key=True, autoincrement=True)
    club_id = Column(Integer)
    player_id = Column(Integer)
    role = Column(String)
    joined_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ClubMessages(Base):
    __tablename__ = "club_messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    club_id = Column(Integer)
    player_id = Column(Integer)
    message = Column(String)
    sent_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Clubs(Base):
    __tablename__ = "clubs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    tag = Column(String)
    description = Column(String, nullable=True)
    trophy_requirement = Column(Integer)
    member_count = Column(Integer)
    president_player_id = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class GameModes(Base):
    __tablename__ = "game_modes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    description = Column(String, nullable=True)
    max_players = Column(Integer)
    win_condition = Column(String)
    is_active = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class HeroAbilities(Base):
    __tablename__ = "hero_abilities"

    id = Column(Integer, primary_key=True, autoincrement=True)
    hero_id = Column(Integer)
    ability_type = Column(String)
    name = Column(String)
    description = Column(String)
    unlock_level = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class HeroSkins(Base):
    __tablename__ = "hero_skins"

    id = Column(Integer, primary_key=True, autoincrement=True)
    hero_id = Column(Integer)
    name = Column(String)
    skin_url = Column(String, nullable=True)
    gem_cost = Column(Integer)
    coin_cost = Column(Integer)
    is_default = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Heroes(Base):
    __tablename__ = "heroes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    rarity = Column(String)
    primary_attack_description = Column(String)
    super_description = Column(String)
    base_health = Column(Integer)
    base_damage = Column(Integer)
    unlock_cost = Column(Integer)
    portrait_url = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class LeaderboardEntries(Base):
    __tablename__ = "leaderboard_entries"

    id = Column(Integer, primary_key=True, autoincrement=True)
    season_id = Column(Integer)
    player_id = Column(Integer)
    trophies = Column(Integer)
    rank = Column(Integer, nullable=True)
    region = Column(String, nullable=True)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class LeaderboardSeasons(Base):
    __tablename__ = "leaderboard_seasons"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    started_at_dt = Column(DateTime, server_default=text_sql("now()"))
    ended_at_dt = Column(DateTime, server_default=text_sql("now()"))
    is_active = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class MatchParticipants(Base):
    __tablename__ = "match_participants"

    id = Column(Integer, primary_key=True, autoincrement=True)
    match_id = Column(Integer)
    player_id = Column(Integer)
    hero_id = Column(Integer)
    team = Column(String)
    damage_dealt = Column(Integer)
    kills = Column(Integer)
    trophies_change = Column(Integer)
    result = Column(String)
    xp_earned = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Matches(Base):
    __tablename__ = "matches"

    id = Column(Integer, primary_key=True, autoincrement=True)
    game_mode_id = Column(Integer)
    arena_id = Column(Integer)
    winning_team = Column(String, nullable=True)
    duration_seconds = Column(Integer)
    started_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    ended_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Notifications(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    player_id = Column(Integer)
    notification_type = Column(String)
    title = Column(String)
    body = Column(String)
    is_read = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PlayerBattlePass(Base):
    __tablename__ = "player_battle_pass"

    id = Column(Integer, primary_key=True, autoincrement=True)
    player_id = Column(Integer)
    season_id = Column(Integer)
    is_premium = Column(Integer)
    current_tier = Column(Integer)
    purchased_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PlayerChestOpenings(Base):
    __tablename__ = "player_chest_openings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    player_id = Column(Integer)
    chest_id = Column(Integer)
    coins_received = Column(Integer)
    power_points_received = Column(Integer)
    hero_received_id = Column(Integer, nullable=True)
    skin_received_id = Column(Integer, nullable=True)
    opened_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PlayerFriends(Base):
    __tablename__ = "player_friends"

    id = Column(Integer, primary_key=True, autoincrement=True)
    player_id = Column(Integer)
    friend_player_id = Column(Integer)
    status = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PlayerHeroes(Base):
    __tablename__ = "player_heroes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    player_id = Column(Integer)
    hero_id = Column(Integer)
    level = Column(Integer)
    power_points = Column(Integer)
    trophies = Column(Integer)
    gadget_unlocked = Column(Integer)
    star_power_1_unlocked = Column(Integer)
    star_power_2_unlocked = Column(Integer)
    equipped_skin_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PlayerPurchases(Base):
    __tablename__ = "player_purchases"

    id = Column(Integer, primary_key=True, autoincrement=True)
    player_id = Column(Integer)
    shop_item_id = Column(Integer)
    gems_spent = Column(Integer)
    coins_spent = Column(Integer)
    real_money_spent = Column(Float)
    purchased_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Players(Base):
    __tablename__ = "players"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    username = Column(String)
    avatar_url = Column(String, nullable=True)
    total_trophies = Column(Integer)
    gem_balance = Column(Integer)
    coin_balance = Column(Integer)
    battle_pass_tier = Column(Integer)
    club_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SeasonRewards(Base):
    __tablename__ = "season_rewards"

    id = Column(Integer, primary_key=True, autoincrement=True)
    season_id = Column(Integer)
    rank_min = Column(Integer)
    rank_max = Column(Integer)
    reward_type = Column(String)
    reward_amount = Column(Integer)
    reward_hero_id = Column(Integer, nullable=True)
    reward_skin_id = Column(Integer, nullable=True)


class ShopItems(Base):
    __tablename__ = "shop_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    item_type = Column(String)
    gem_price = Column(Integer)
    real_money_price = Column(Float)
    hero_id = Column(Integer, nullable=True)
    skin_id = Column(Integer, nullable=True)
    gems_granted = Column(Integer)
    coins_granted = Column(Integer)
    is_daily_deal = Column(Integer)
    is_active = Column(Integer)
    available_from_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    available_until_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


