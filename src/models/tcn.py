from __future__ import annotations

import torch
from torch import nn


class TemporalBlock(nn.Module):
    def __init__(self, in_channels: int, out_channels: int, kernel_size: int, dilation: int, dropout: float) -> None:
        super().__init__()
        padding = (kernel_size - 1) * dilation
        self.net = nn.Sequential(
            nn.Conv1d(in_channels, out_channels, kernel_size, padding=padding, dilation=dilation),
            Chomp1d(padding),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Conv1d(out_channels, out_channels, kernel_size, padding=padding, dilation=dilation),
            Chomp1d(padding),
            nn.ReLU(),
            nn.Dropout(dropout),
        )
        self.downsample = nn.Conv1d(in_channels, out_channels, kernel_size=1) if in_channels != out_channels else nn.Identity()
        self.relu = nn.ReLU()

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        out = self.net(x)
        return self.relu(out + self.downsample(x))


class Chomp1d(nn.Module):
    def __init__(self, chomp_size: int) -> None:
        super().__init__()
        self.chomp_size = chomp_size

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        if self.chomp_size == 0:
            return x
        return x[:, :, :-self.chomp_size].contiguous()


class TCNEncoder(nn.Module):
    def __init__(
        self,
        in_channels: int = 6,
        channels: tuple[int, ...] = (32, 64, 64),
        kernel_size: int = 3,
        dropout: float = 0.2,
        embedding_dim: int = 64,
    ) -> None:
        super().__init__()
        layers = []
        last_channels = in_channels
        for level, out_channels in enumerate(channels):
            layers.append(
                TemporalBlock(
                    in_channels=last_channels,
                    out_channels=out_channels,
                    kernel_size=kernel_size,
                    dilation=2**level,
                    dropout=dropout,
                )
            )
            last_channels = out_channels
        self.network = nn.Sequential(*layers)
        self.pool = nn.AdaptiveAvgPool1d(1)
        self.proj = nn.Linear(last_channels, embedding_dim)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        features = self.network(x)
        pooled = self.pool(features).squeeze(-1)
        return self.proj(pooled)


class TCNRegressor(nn.Module):
    def __init__(self, in_channels: int = 6, dropout: float = 0.2, embedding_dim: int = 64) -> None:
        super().__init__()
        self.encoder = TCNEncoder(in_channels=in_channels, dropout=dropout, embedding_dim=embedding_dim)
        self.head = nn.Sequential(
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(embedding_dim, 32),
            nn.ReLU(),
            nn.Linear(32, 2),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        embedding = self.encoder(x)
        return self.head(embedding)
