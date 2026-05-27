from __future__ import annotations

import torch
from torch import nn

from src.models.mlp import MLPEncoder
from src.models.tcn import TCNEncoder


class MovementFusionRegressor(nn.Module):
    def __init__(
        self,
        raw_in_channels: int = 6,
        movement_dim: int = 12,
        dropout: float = 0.2,
        raw_embedding_dim: int = 64,
        movement_embedding_dim: int = 32,
    ) -> None:
        super().__init__()
        self.raw_encoder = TCNEncoder(
            in_channels=raw_in_channels,
            dropout=dropout,
            embedding_dim=raw_embedding_dim,
        )
        self.movement_encoder = MLPEncoder(
            input_dim=movement_dim,
            embedding_dim=movement_embedding_dim,
            dropout=dropout,
        )
        self.head = nn.Sequential(
            nn.Linear(raw_embedding_dim + movement_embedding_dim, 64),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(64, 2),
        )

    def forward(self, raw: torch.Tensor, movement: torch.Tensor) -> torch.Tensor:
        raw_embedding = self.raw_encoder(raw)
        movement_embedding = self.movement_encoder(movement)
        fused = torch.cat([raw_embedding, movement_embedding], dim=1)
        return self.head(fused)


class RawContactFusionRegressor(nn.Module):
    def __init__(
        self,
        raw_in_channels: int = 6,
        contact_dim: int = 18,
        dropout: float = 0.2,
        raw_embedding_dim: int = 64,
        contact_embedding_dim: int = 32,
    ) -> None:
        super().__init__()
        self.raw_encoder = TCNEncoder(
            in_channels=raw_in_channels,
            dropout=dropout,
            embedding_dim=raw_embedding_dim,
        )
        self.contact_encoder = MLPEncoder(
            input_dim=contact_dim,
            embedding_dim=contact_embedding_dim,
            dropout=dropout,
        )
        self.head = nn.Sequential(
            nn.Linear(raw_embedding_dim + contact_embedding_dim, 64),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(64, 2),
        )

    def forward(self, raw: torch.Tensor, contact: torch.Tensor) -> torch.Tensor:
        raw_embedding = self.raw_encoder(raw)
        contact_embedding = self.contact_encoder(contact)
        fused = torch.cat([raw_embedding, contact_embedding], dim=1)
        return self.head(fused)


class RawMovementContactFusionRegressor(nn.Module):
    def __init__(
        self,
        raw_in_channels: int = 6,
        movement_dim: int = 12,
        contact_dim: int = 18,
        dropout: float = 0.2,
        raw_embedding_dim: int = 64,
        movement_embedding_dim: int = 32,
        contact_embedding_dim: int = 32,
    ) -> None:
        super().__init__()
        self.raw_encoder = TCNEncoder(
            in_channels=raw_in_channels,
            dropout=dropout,
            embedding_dim=raw_embedding_dim,
        )
        self.movement_encoder = MLPEncoder(
            input_dim=movement_dim,
            embedding_dim=movement_embedding_dim,
            dropout=dropout,
        )
        self.contact_encoder = MLPEncoder(
            input_dim=contact_dim,
            embedding_dim=contact_embedding_dim,
            dropout=dropout,
        )
        self.head = nn.Sequential(
            nn.Linear(raw_embedding_dim + movement_embedding_dim + contact_embedding_dim, 64),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(64, 2),
        )

    def forward(self, raw: torch.Tensor, movement: torch.Tensor, contact: torch.Tensor) -> torch.Tensor:
        raw_embedding = self.raw_encoder(raw)
        movement_embedding = self.movement_encoder(movement)
        contact_embedding = self.contact_encoder(contact)
        fused = torch.cat([raw_embedding, movement_embedding, contact_embedding], dim=1)
        return self.head(fused)
