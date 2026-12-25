# Schema are for your database shape

from sqlalchemy import ForeignKey
from sqlalchemy.orm import relationship, Mapped, mapped_column, declarative_base
from app.enums import QuestTypesEnum
from datetime import datetime
from typing import List, Optional
import uuid

Base = declarative_base()

class Quest(Base):
    """Quest Information

    - id: ID of the quest created by using uuid
    - quest_name: Name of the quest
    - quest_type: Type of the quest (Archon, World, Commission),
    - completed: State of quest, newly created quest have "False" completed state
    - completion_primogems: The number of primogems the player receives once they are done with the quest
    - remaining_days: Remaining days until the deadline for the quest
    
    - navigations: list of navigations (smallest type of tasks) to complete in a quest (grand or chain)
    
    - grand_quest_id: ID of the quest if quest is a chain quest
    - grand_quest: the parent quest (optional when the quest is a parent itself)
    - chain_quests: list of child quests
    
    - prerequisites: list of quests needed to be completed before attempting current quest
    - locks: list of quests current quest can unlock
    - prerequisites_dependencies: list of prerequisites dependencies
    - locked_dependencies: list of locked dependencies
    """
    __tablename__ = "quest"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4, index=True, unique=True)
    quest_type: Mapped[QuestTypesEnum] = mapped_column(default=QuestTypesEnum.archon, index=True)
    quest_name: Mapped[str] = mapped_column(index=True)
    completed: Mapped[bool] = mapped_column(default=False)
    completion_primogems: Mapped[int] = mapped_column(index=True)
    remaining_days: Mapped[Optional[datetime]] = mapped_column(index=True)

    # 1-to-N relationship
    navigations: Mapped[List["Navigation"]] = relationship(
        back_populates="quest",
        cascade="all, delete-orphan"
    )

    # 1-to-N Grand Quests to Chain Quests
    grand_quest_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("quest.id"))
    grand_quest: Mapped[Optional["Quest"]] = relationship("Quest", back_populates="chain_quests", remote_side=[id])
    chain_quests: Mapped[List["Quest"]] = relationship("Quest", back_populates="grand_quest")

    # Self referential Many to Many with Association Object
    # Direct links to the prerequisite and the current locked quest
    # Prerequisites: quests that must be done before this quest
    prerequisites: Mapped[List["Quest"]] = relationship(
        "Quest",
        secondary="quests_dependencies",
        primaryjoin="Quest.id==QuestDependencies.locked_quest_id",
        secondaryjoin="Quest.id==QuestDependencies.prerequisite_quest_id",
        back_populates="locks", 
        viewonly=True
    )

    # Locks: quest that this quest unlocks
    locks: Mapped[List["Quest"]] = relationship(
        "Quest",
        secondary="quests_dependencies", 
        primaryjoin="Quest.id==QuestDependencies.prerequisite_quest_id",
        secondaryjoin="Quest.id==QuestDependencies.locked_quest_id",
        back_populates="prerequisites", 
        viewonly=True
    )
    
    # Association between
    # The quests where this quest is locked
    prerequisites_dependencies: Mapped[List["QuestDependencies"]] = relationship(
        "QuestDependencies",
        foreign_keys="[QuestDependencies.locked_quest_id]",
        back_populates="locked_quest"
    )

    # The quests where this quest unlocks
    locked_dependencies: Mapped[List["QuestDependencies"]] = relationship(
        "QuestDependencies",
        foreign_keys="[QuestDependencies.prerequisite_quest_id]",
        back_populates="prerequisite_quest"
    )

    @property
    def is_locked(self) -> bool:
        if not self.prerequisites:
            return False
        
        for pre_req in self.prerequisites:
            if not pre_req.completed:
                return True
        return False
    
    @property
    def has_chain_quests(self) -> bool:
        return len(self.chain_quests) > 0

class QuestDependencies(Base):
    """Quest dependencies:
        - locked_quest_id: the id of the current quest in the chain
        - prerequisite_quest_id: the id of the quest that are blocked by this quest
    """
    __tablename__ = "quests_dependencies"

    locked_quest_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("quest.id"), primary_key=True, index=True)
    prerequisite_quest_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("quest.id"), primary_key=True, index=True)

    # Association between dependencies -> current locked quests
    locked_quest: Mapped["Quest"] = relationship(
        "Quest",
        foreign_keys=[locked_quest_id],
        back_populates="prerequisites_dependencies"
    )
    # Association between dependencies -> prerequisite quests
    prerequisite_quest: Mapped["Quest"] = relationship(
        "Quest",
        foreign_keys=[prerequisite_quest_id],
        back_populates="locked_dependencies"
    )

class Navigation(Base):
    __tablename__ = "navigations"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4, index=True)
    description: Mapped[str] = mapped_column(index=True)
    status: Mapped[bool] = mapped_column(default=False)
    quest_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("quest.id"))
    quest: Mapped["Quest"] = relationship(back_populates="navigations")


def order_chain_quests(chains) -> list:
    """Return chain quests in play order.

    Order isn't stored in a column; it is encoded by the automatic dependency
    between consecutive chains (chain N is locked by chain N-1), so walk that
    linked list from the head. Unlinked leftovers keep their given order.
    """
    chains = list(chains)
    by_id = {c.id: c for c in chains}
    next_of = {}
    has_prev = set()
    for c in chains:
        for dep in c.prerequisites_dependencies:
            if dep.prerequisite_quest_id in by_id:
                next_of.setdefault(dep.prerequisite_quest_id, c)
                has_prev.add(c.id)
    ordered, seen = [], set()
    for head in (c for c in chains if c.id not in has_prev):
        node = head
        while node is not None and node.id not in seen:
            ordered.append(node)
            seen.add(node.id)
            node = next_of.get(node.id)
    ordered.extend(c for c in chains if c.id not in seen)
    return ordered
