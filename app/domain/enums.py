from enum import Enum


class Category(str, Enum):
	"""Business category assigned to a customer complaint."""

	BILLING = "billing"
	TECHNICAL = "technical"
	ACCOUNT = "account"
	DELIVERY = "delivery"
	OTHER = "other"


class Team(str, Enum):
	"""Support team responsible for handling a complaint."""

	BILLING_SUPPORT = "billing_support"
	TECHNICAL_SUPPORT = "technical_support"
	ACCOUNT_SUPPORT = "account_support"
	LOGISTICS = "logistics"
	GENERAL_SUPPORT = "general_support"


class Priority(str, Enum):
	"""Urgency level assigned to a complaint."""

	LOW = "low"
	MEDIUM = "medium"
	HIGH = "high"
	URGENT = "urgent"


class DecisionSource(str, Enum):
	"""Origin of a triage decision."""

	AI = "ai"
	RULE_BASED = "rule_based"
	HUMAN = "human"
