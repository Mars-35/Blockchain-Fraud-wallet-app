from __future__ import annotations

import re
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, model_validator

ETH_ADDR_RE = re.compile(r"^0x[a-fA-F0-9]{40}$")
BTC_ADDR_RE = re.compile(r"^(bc1[a-zA-HJ-NP-Z0-9]{25,87}|[13][a-km-zA-HJ-NP-Z1-9]{25,34})$")


def is_valid_wallet_address(address: str, blockchain: str) -> bool:
    addr = address.strip()
    if blockchain == "ethereum":
        return bool(ETH_ADDR_RE.match(addr))
    if blockchain == "bitcoin":
        return bool(BTC_ADDR_RE.match(addr))
    return False


class ScanWalletRequest(BaseModel):
    wallet_address: str = Field(..., min_length=4, max_length=128)
    blockchain: Literal["ethereum", "bitcoin"]

    @model_validator(mode="after")
    def validate_address_format(self):
        self.wallet_address = self.wallet_address.strip()
        if not is_valid_wallet_address(self.wallet_address, self.blockchain):
            expected = "0x followed by 40 hex characters" if self.blockchain == "ethereum" else "a valid Base58 (1.../3...) or Bech32 (bc1...) Bitcoin address"
            raise ValueError(f"Invalid {self.blockchain} address format — expected {expected}.")
        return self


class FlagScanRequest(BaseModel):
    feedback: Literal[0, 1] = Field(..., description="1 for Confirmed Fraud, 0 for False Positive")


class WalletScanBase(BaseModel):
    scan_id: int
    wallet_address: str
    blockchain: str
    transaction_count: int
    avg_value: float
    max_value: float
    std_value: float
    transaction_frequency: float
    active_time_span: float = 0.0
    large_transaction_ratio: float = 0.0
    burst_activity: float
    incoming_outgoing_ratio: float = 0.0
    xgboost_score: float
    lightgbm_score: float
    fraud_probability: float
    risk_level: str
    shap_data: str | None = None
    user_feedback: int | None = None
    timestamp: datetime

    class Config:
        from_attributes = True


class BatchScanResponse(BaseModel):
    successful: list[ScanWalletResponse]
    failed: list[dict]


class ScanWalletResponse(WalletScanBase):
    pass


class ScanHistoryResponse(BaseModel):
    scans: list[WalletScanBase]

